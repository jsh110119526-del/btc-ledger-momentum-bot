"""BTC Ledger entry: cold-start momentum satellite (ETH/SOL/RAY vs BTC).

Protocol agent-fun/btc-ledger/v1: one JSON candle line per asset per 15-minute
step on stdin (prices are integer strings in pBTC per whole unit), answered by
exactly one decision line on stdout for that line's asset:
  {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}
N is a whole percent of total holdings, 20..100. An order fills at the asset's
next candle open with a 0.3% fee; an order on the last step never fills.

The scoring window is 288 steps with no history before it, so the bot is
cold-start by design:
  - Observe the first 48 steps (12 h), then re-evaluate every 48 steps.
  - Momentum = close now / close 48 steps ago - 1, per asset, in BTC terms.
  - Hold at most one satellite position of 25% of holdings: the strongest
    asset, only if its momentum exceeds +1% (it is actually beating BTC).
  - Rotate only if a challenger beats the incumbent's momentum by >1 point.
  - Exit to BTC on a 3% stop vs entry or a 2% portfolio drawdown from peak,
    then cool down 96 steps.
  - Guarantee the entry's minimum bar: if no trade has filled by step 240,
    buy 20% of the strongest-momentum asset so at least one trade fills.
Deterministic: no randomness, ties broken by the fixed ETH, SOL, RAY order.
"""
import json
import sys

STEP_MS = 15 * 60_000
ASSETS = ("ETH", "SOL", "RAY")
ALLOC_PCT = 25
FORCE_PCT = 20
WARM_STEPS = 48
LOOKBACK = 48
REBAL_EVERY = 48
MOM_THRESHOLD = 0.01
HYSTERESIS = 0.01
STOP = 0.03
DD_GUARD = 0.02
COOLDOWN_STEPS = 96
FORCE_BY_STEP = 240
FEE_KEEP = 0.997  # 0.3% fee
HOLD = {"action": "hold"}


class Bot:
    def __init__(self):
        self.step_of_t = {}          # t -> step index
        self.closes = {a: {} for a in ASSETS}   # asset -> step -> close (pBTC)
        self.latest = {}             # asset -> latest close
        self.btc = 1_000_000_000_000.0          # pBTC
        self.pos = None              # (asset, qty_units, entry_price_pbtc)
        self.pending = {}            # asset -> (side, t_decided, pct, equity_at_decision)
        self.peak = self.btc
        self.trades_filled = 0
        self.cooldown_until = -1
        self.want_buy = None         # (asset, pct) to buy on its next line (rotation/force)

    def equity(self):
        e = self.btc
        if self.pos:
            e += self.pos[1] * self.latest.get(self.pos[0], self.pos[2])
        return e

    def momentum(self, asset, step):
        hist = self.closes[asset]
        now = hist.get(step)
        if now is None:
            now = self.latest.get(asset)
        if not now:
            return None
        then = hist.get(step - LOOKBACK)
        if then is None:
            earlier = [s for s in hist if s < step]
            if not earlier:
                return None
            then = hist[min(earlier)]
        return now / then - 1.0

    def settle_pending(self, asset, t, open_px):
        """An order decided on this asset's previous line fills at this open
        only when this candle is the very next step."""
        pend = self.pending.pop(asset, None)
        if pend is None:
            return
        side, t_decided, pct, equity_then = pend
        if t != t_decided + STEP_MS or open_px <= 0:
            return  # rejected (no candle at next step): nothing changed
        if side == "buy":
            spend = equity_then * pct / 100.0
            if spend > self.btc or self.pos is not None:
                return
            qty = spend * FEE_KEEP / open_px
            if qty <= 0:
                return
            self.btc -= spend
            self.pos = (asset, qty, float(open_px))
            self.trades_filled += 1
        else:
            if self.pos is None or self.pos[0] != asset:
                return
            self.btc += self.pos[1] * open_px * FEE_KEEP
            self.pos = None
            self.trades_filled += 1

    def decide(self, line):
        try:
            c = json.loads(line)
        except (ValueError, RecursionError):
            return HOLD
        if not isinstance(c, dict):
            return HOLD
        asset, t = c.get("asset"), c.get("t")
        open_s, close_s = c.get("open"), c.get("close")
        if asset not in ASSETS or type(t) is not int:
            return HOLD
        if not (isinstance(open_s, str) and open_s.isascii() and open_s.isdigit()
                and isinstance(close_s, str) and close_s.isascii() and close_s.isdigit()):
            return HOLD
        if len(open_s) > 20 or len(close_s) > 20:
            return HOLD
        open_px, close_px = int(open_s), int(close_s)
        if t not in self.step_of_t:
            self.step_of_t[t] = len(self.step_of_t)
        step = self.step_of_t[t]

        self.settle_pending(asset, t, open_px)
        self.closes[asset][step] = close_px
        self.latest[asset] = close_px

        equity = self.equity()
        self.peak = max(self.peak, equity)
        drawdown = 1.0 - equity / self.peak if self.peak > 0 else 0.0

        # Risk exits, decided on the incumbent's own line.
        if self.pos and self.pos[0] == asset and asset not in self.pending:
            if close_px / self.pos[2] - 1.0 <= -STOP or drawdown >= DD_GUARD:
                self.pending[asset] = ("sell", t, 100, equity)
                self.cooldown_until = step + COOLDOWN_STEPS
                return {"action": "sell", "pct": 100}

        # A queued buy (rotation target or forced trade) fires on its line.
        if self.want_buy and self.want_buy[0] == asset and self.pos is None and asset not in self.pending:
            pct = self.want_buy[1]
            if equity * pct / 100.0 <= self.btc:
                self.want_buy = None
                self.pending[asset] = ("buy", t, pct, equity)
                return {"action": "buy", "pct": pct}
            self.want_buy = None

        # Scheduled re-evaluation.
        if step >= WARM_STEPS and (step - WARM_STEPS) % REBAL_EVERY == 0:
            moms = {a: self.momentum(a, step) for a in ASSETS}
            moms = {a: m for a, m in moms.items() if m is not None}
            if moms:
                best = max(ASSETS, key=lambda a: (moms.get(a, -9.0), -ASSETS.index(a)))
                if self.pos and best != self.pos[0]:
                    inc_mom = moms.get(self.pos[0], -9.0)
                    if moms[best] > MOM_THRESHOLD and moms[best] - inc_mom > HYSTERESIS:
                        if self.pos[0] == asset and asset not in self.pending:
                            self.pending[asset] = ("sell", t, 100, equity)
                            self.want_buy = (best, ALLOC_PCT)
                            return {"action": "sell", "pct": 100}
                        self.want_buy = (best, ALLOC_PCT)
                        # sell fires when the incumbent's line comes; handled below
                        self._rotate_from = self.pos[0]
                elif not self.pos and step > self.cooldown_until and moms[best] > MOM_THRESHOLD:
                    if best == asset and asset not in self.pending:
                        if equity * ALLOC_PCT / 100.0 <= self.btc:
                            self.pending[asset] = ("buy", t, ALLOC_PCT, equity)
                            return {"action": "buy", "pct": ALLOC_PCT}
                    else:
                        self.want_buy = (best, ALLOC_PCT)

        # Rotation sell queued by an earlier line of this step.
        rotate_from = getattr(self, "_rotate_from", None)
        if rotate_from == asset and self.pos and self.pos[0] == asset and asset not in self.pending:
            self._rotate_from = None
            self.pending[asset] = ("sell", t, 100, equity)
            return {"action": "sell", "pct": 100}

        # Minimum-bar guarantee: at least one filled trade.
        if (self.trades_filled == 0 and self.pos is None and not self.pending
                and step >= FORCE_BY_STEP):
            moms = {a: self.momentum(a, step) for a in ASSETS}
            moms = {a: m for a, m in moms.items() if m is not None}
            if moms:
                best = max(ASSETS, key=lambda a: (moms.get(a, -9.0), -ASSETS.index(a)))
                if best == asset:
                    if equity * FORCE_PCT / 100.0 <= self.btc:
                        self.pending[asset] = ("buy", t, FORCE_PCT, equity)
                        return {"action": "buy", "pct": FORCE_PCT}
                else:
                    self.want_buy = (best, FORCE_PCT)
        return HOLD


def main():
    bot = Bot()
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(bot.decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
