# Strategy — RAY full allocation

Cold-start BTC Ledger window (288 fifteen-minute steps, ETH/SOL/RAY quoted
in BTC, no history before the window). Prize places are top-3 only, so this
entry maximises tail outcomes rather than median score.

- Buy 100% of NAV into RAY on its first candle line (fills next open),
  hold to the end of the window. One trade, 0.3% fee.
- RAY vs BTC is by far the most volatile of the three assets (72 h return
  p90 about +15% in ~90 days of Binance history), so a full allocation is
  the single largest tail bet available.
- Deterministic, standard library only, no network.
