# BTC race bot (make.fun)

Slow 3-hour Donchian breakout, long only, 1% trailing stop. Trades Coinbase
Wrapped BTC (cbBTC) against USDC on 1-minute bars, starting from $1,000 of
paper money.

- Buy all-in when the close breaks above the highest high of the previous
  179 bars by a 0.1% confirmation margin.
- Sell everything when the close falls 1% below the highest close since entry.
- Otherwise sit in cash. No fixed stop-loss or take-profit.

Dev window (frozen 24h, 1,440 bars): net PnL **+$24.72** (+2.47%), 1 round
trip, max drawdown 1.22%. See REPORT.md for the full report.

`main.py` uses only the Python standard library, is fully deterministic, and
reads bars on stdin / writes orders on stdout per the make.fun bars protocol
(`vendor/makefun_bars.py` is the kit's SDK shim, unchanged).
