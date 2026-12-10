"""BTC Ledger entry: aggressive momentum, full allocation.

Protocol: one JSON candle per asset per 15-minute step on stdin
(ETH, SOL, RAY quoted in BTC, in that order within each step), one
JSON decision per line on stdout. Prize places are top-3 only, so
this entry maximises the right tail instead of the median score.

Observe the first 48 steps (12 hours), then buy 100% of NAV into the
asset with the strongest 48-step momentum against BTC and hold to
the end. No stop-loss and no rotation: backtests showed tight exits
and frequent switching cut the tail that can actually place.
Deterministic; ties break in the fixed ETH, SOL, RAY order.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")
DECIDE_STEP = 48


class Bot:
    def __init__(self):
        self.step_of = {}
        self.closes = {asset: {} for asset in ASSETS}
        self.bought = False
        self.want = None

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
        except Exception:
            return {"action": "hold"}
        if stamp not in self.step_of:
            self.step_of[stamp] = len(self.step_of)
        step = self.step_of[stamp]
        self.closes[asset][step] = close

        # The winner may not be this line's asset; issue the order on
        # the winner's next line so no unseen candle is ever used.
        if self.want == asset and not self.bought:
            self.bought = True
            self.want = None
            return {"action": "buy", "pct": 100}
        if step == DECIDE_STEP and not self.bought and self.want is None:
            if all(0 in self.closes[a] and step in self.closes[a] for a in ASSETS):
                momentum = {
                    a: self.closes[a][step] / self.closes[a][0] - 1 for a in ASSETS
                }
                best = max(ASSETS, key=lambda a: (momentum[a], -ASSETS.index(a)))
                if best == asset:
                    self.bought = True
                    return {"action": "buy", "pct": 100}
                self.want = best
        return {"action": "hold"}


def main():
    bot = Bot()
    for raw in sys.stdin.buffer:
        decision = bot.decide(raw.decode("utf-8", errors="replace"))
        sys.stdout.write(json.dumps(decision, separators=(",", ":")) + "\n")
        sys.stdout.flush()


main()
