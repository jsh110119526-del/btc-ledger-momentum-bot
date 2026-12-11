"""BTC Ledger entry: full allocation to SOL, held to the end.

Protocol: one JSON candle per asset per 15-minute step on stdin
(ETH, SOL, RAY quoted in BTC), one JSON decision per line on stdout.

Buy 100% of NAV into SOL on its first line; the order fills at the
next candle's open. Hold for the rest of the window; the harness
liquidates the position at the end. Deterministic, standard
library only, no network access.
"""

import json
import sys


def main():
    bought = False
    for raw in sys.stdin.buffer:
        decision = {"action": "hold"}
        if not bought:
            try:
                candle = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception:
                candle = None
            if isinstance(candle, dict) and candle.get("asset") == "SOL":
                bought = True
                decision = {"action": "buy", "pct": 100}
        sys.stdout.write(json.dumps(decision, separators=(",", ":")) + "\n")
        sys.stdout.flush()


main()
