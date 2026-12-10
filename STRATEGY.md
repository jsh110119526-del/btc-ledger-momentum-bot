# Strategy — RAY with take-profit

Cold-start BTC Ledger window: 288 fifteen-minute steps, ETH/SOL/RAY
quoted in BTC, no history before the window. Prize places are top-3
only, so this entry maximises tail outcomes rather than median score.

- Buy 100% of NAV into RAY on its first candle line; the order fills
  at the next candle's open, which becomes the entry price.
- Mark NAV in BTC at each RAY close with the 0.3% buy fee applied.
  Track the NAV peak and the worst drawdown from that peak.
- Estimated liquidation score = NAV after another 0.3% sell fee,
  multiplied by one minus the worst drawdown so far. This mirrors
  the official scoring: final BTC times one minus max drawdown,
  with the forced liquidation fee at the end.
- Sell everything once the estimated score reaches 1.12; otherwise
  hold to the end. Sell pct is relative to portfolio NAV, so a
  sell of 100 exits the position fully.
- This covers a spike-then-fade RAY path that a plain full-allocation
  hold would give back before the window closes.
- Deterministic, standard library only, no network access.
