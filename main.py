"""BTC Ledger SOL variant: commit the whole book to SOL at the open.

Reads one JSON candle per asset per 15-minute step on stdin, with
ETH, SOL and RAY quoted against BTC. The first SOL candle triggers
a buy for the full net asset value; the fill lands on the next
candle's open. After that the position is simply held and the
harness liquidates it at the end of the scoring window.
"""

import json
import sys

TARGET_ASSET = "SOL"
ALLOCATION_PCT = 100  # full allocation: this variant bets on one asset


def parse_candle(raw_line):
    try:
        candle = json.loads(raw_line.decode("utf-8", errors="replace"))
    except Exception:
        return None
    return candle if isinstance(candle, dict) else None


def main():
    position_open = False
    for raw_line in sys.stdin.buffer:
        decision = {"action": "hold"}
        if not position_open:
            candle = parse_candle(raw_line)
            if candle is not None and candle.get("asset") == TARGET_ASSET:
                position_open = True
                decision = {"action": "buy", "pct": ALLOCATION_PCT}
        sys.stdout.write(json.dumps(decision, separators=(",", ":")) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
