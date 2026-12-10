"""BTC Ledger entry: full allocation to RAY with a take-profit exit.

Protocol: one JSON candle per asset per 15-minute step on stdin
(ETH, SOL, RAY quoted in BTC), one JSON decision per line on stdout.
Prize places are top-3 only, so this entry takes the largest tail
bet available, but locks it in instead of giving a spike back.

Buy 100% of NAV into RAY on its first line. The order fills at the
next candle's open, which becomes the entry price. From then on,
mark NAV in BTC at each RAY close with the 0.3% buy fee applied,
track the peak and the worst drawdown from it, and estimate the
liquidation score as NAV after another 0.3% sell fee, multiplied
by one minus that drawdown. Sell everything (pct is relative to
portfolio NAV, so 100 exits fully) once the estimate reaches 1.12.
Otherwise hold to the end, where the harness liquidates the
position. Deterministic, standard library only, no network access.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")
TARGET_SCORE = 1.12
FEE_KEEP = 0.997


class Bot:
    def __init__(self):
        self.step_of = {}
        self.bought = False
        self.sold = False
        self.entry = None
        self.peak = 1.0
        self.max_drawdown = 0.0

    def decide(self, line):
        try:
            candle = json.loads(line)
        except Exception:
            return {"action": "hold"}
        asset, stamp = candle.get("asset"), candle.get("t")
        if asset not in ASSETS or type(stamp) is not int:
            return {"action": "hold"}
        try:
            close = int(candle["close"])
            open_ = int(candle["open"])
        except Exception:
            return {"action": "hold"}
        if stamp not in self.step_of:
            self.step_of[stamp] = len(self.step_of)
        step = self.step_of[stamp]
        if asset != "RAY":
            return {"action": "hold"}
        if not self.bought:
            self.bought = True
            return {"action": "buy", "pct": 100}
        if self.sold:
            return {"action": "hold"}
        if self.entry is None:
            if step < 1:
                return {"action": "hold"}
            self.entry = open_
        nav = FEE_KEEP * close / self.entry
        self.peak = max(self.peak, nav)
        self.max_drawdown = max(self.max_drawdown, 1 - nav / self.peak)
        estimated = nav * FEE_KEEP * (1 - self.max_drawdown)
        if estimated >= TARGET_SCORE:
            self.sold = True
            return {"action": "sell", "pct": 100}
        return {"action": "hold"}


def main():
    bot = Bot()
    for raw in sys.stdin.buffer:
        decision = bot.decide(raw.decode("utf-8", errors="replace"))
        sys.stdout.write(json.dumps(decision, separators=(",", ":")) + "\n")
        sys.stdout.flush()


main()
