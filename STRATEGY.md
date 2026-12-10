# Strategy — aggressive momentum

Cold-start BTC Ledger window: 288 fifteen-minute steps, ETH/SOL/RAY
quoted in BTC, no history before the window. Prize places are top-3
only, so this entry maximises tail outcomes rather than median score.

- Observe the first 48 steps (12 hours) without trading.
- At step 48, rank the three assets by 48-step momentum against BTC
  and buy 100% of NAV into the strongest, then hold to the end.
- Exactly one trade: the 0.3% fee is paid on entry and again on the
  forced liquidation at the end, nothing in between.
- No stop-loss, no rotation. Rolling-window backtests over roughly
  90 days showed tight exits and frequent switching shrink the
  right tail, which is the only region that can place top-3.
- Orders respect the ETH, SOL, RAY line order inside a step: when
  the winner is not the current line's asset, the order waits for
  that asset's next line, so no unseen candle is ever used.
- Ties break in the fixed ETH, SOL, RAY order. Deterministic,
  standard library only, no network access.
