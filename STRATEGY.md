# Strategy — RAY full allocation

Cold-start BTC Ledger window: 288 fifteen-minute steps, ETH/SOL/RAY
quoted in BTC, no history before the window. Prize places are top-3
only, so this entry maximises tail outcomes rather than median score.

- Buy 100% of NAV into RAY on its first candle line (the order fills
  at the next candle's open), then hold to the end of the window.
- Exactly one trade, so the 0.3% fee is paid once on entry and once
  on the forced liquidation at the end.
- RAY against BTC is by far the most volatile of the three assets:
  in roughly 90 days of Binance history its 72-hour return had a p90
  near +15%, versus about +2% for ETH and +4% for SOL. A full
  allocation is therefore the single largest tail bet available.
- No stop-loss: backtests showed tight exits cut the right tail,
  which is the only part of the distribution that can place top-3.
- Deterministic, standard library only, no network access.
