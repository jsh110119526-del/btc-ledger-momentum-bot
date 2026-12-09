# Strategy

Cold-start momentum satellite for the BTC Ledger window (288 fifteen-minute
steps, ETH/SOL/RAY quoted in BTC, no history before the window).

- Observe the first 48 steps (12 h). Re-evaluate every 48 steps after that.
- Momentum per asset = close now / close 48 steps ago − 1, in BTC terms.
- Hold at most one satellite position of 25% of total holdings: the strongest
  asset, only when its momentum exceeds +1% (it is beating BTC, not just
  falling slowest). The rest stays in BTC.
- Rotate only when a challenger beats the incumbent's momentum by more than
  1 percentage point, to keep the 0.3% per-trade fee from eating the edge.
- Risk exits: sell the whole satellite if it is down 3% vs BTC since entry,
  or if portfolio drawdown from peak reaches 2%; then cool down 96 steps.
- Minimum bar: if no trade has filled by step 240, buy 20% of the
  strongest-momentum asset so the entry has at least one filled trade.
- Deterministic, standard library only, no network. Ties break in the fixed
  ETH, SOL, RAY order. Orders are tracked locally and assumed filled at the
  next candle's open when that candle is the very next step.

Backtest (historical Binance 15m closes, ETH/SOL vs BTC and RAY via
RAYUSDT/BTCUSDT, ~90 days, rolling cold-start 72 h windows stepped daily,
fills approximated at decision close): median score 0.9882, p10 0.9688,
p90 1.0050, median final 0.9978 BTC, median worst drawdown 1.27%,
median 2 trades. Pure BTC holding scores 1.0 but has no filled trade and
takes no prize. Historical windows do not predict the scored window.
