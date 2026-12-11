# Strategy — SOL full allocation

Cold-start BTC Ledger window: 288 fifteen-minute steps, ETH/SOL/RAY
quoted in BTC, no history before the window. Prize places are top-3
only, so this entry takes a single-asset tail bet rather than
optimising the median score.

- Buy 100% of NAV into SOL on its first candle line; the order fills
  at the next candle's open.
- Hold for the rest of the window; the harness liquidates the
  position at the end with the usual 0.3% fee.
- This is the SOL counterpart of the RAY full-allocation entry,
  covering a window where SOL outperforms BTC outright.
- Deterministic, standard library only, no network access.
