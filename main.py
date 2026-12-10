"""BTC Ledger entry: full allocation to RAY, held to the end.

Protocol: one JSON candle per asset per 15-minute step on stdin
(ETH, SOL, RAY quoted in BTC), one JSON decision per line on stdout.
Prize places are top-3 only, so this entry takes the largest tail bet
available: RAY is far more volatile against BTC than ETH or SOL.
Buy 100% of NAV on the first RAY line, then hold to the end of the
288-step window; the position is liquidated by the harness at the
close. Deterministic, standard library only, no network access.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")


class Bot:
    def __init__(self):
        self.bought = False

    def decide(self, line):
        try:
            candle = json.loads(line)
        except Exception:
            return {"action": "hold"}
        asset = candle.get("asset")
        if asset not in ASSETS or type(candle.get("t")) is not int:
            return {"action": "hold"}
        if asset == "RAY" and not self.bought:
            self.bought = True
            return {"action": "buy", "pct": 100}
        return {"action": "hold"}


def main():
    bot = Bot()
    for raw in sys.stdin.buffer:
        decision = bot.decide(raw.decode("utf-8", errors="replace"))
        sys.stdout.write(json.dumps(decision, separators=(",", ":")) + "\n")
        sys.stdout.flush()


main()
