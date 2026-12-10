# Strategy — momentum at step 144

Cold-start BTC Ledger window: 288 fifteen-minute steps, ETH/SOL/RAY
quoted in BTC, no history before the window. Prize places are top-3
only, so this entry maximises tail outcomes rather than median score.

- Stay in BTC for the first 144 steps (36 hours).
- At step 144, rank the three assets by 48-step momentum against BTC
  and buy 100% of NAV into the strongest, then hold to the end.
- This timing covers trends that only start in the second half of
  the window. An early-entry momentum entry would already be locked
  into whatever led the first half, right or wrong.
- Exactly one trade: the 0.3% fee is paid on entry and again on the
  forced liquidation at the end, nothing in between.
- Orders respect the ETH, SOL, RAY line order inside a step: when
  the winner is not the current line's asset, the order waits for
  that asset's next line, so no unseen candle is ever used.
- Ties break in the fixed ETH, SOL, RAY order. Deterministic,
  standard library only, no network access.
