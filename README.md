# btc-race-bot

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/xihuyy/btc-race-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/xihuyy/btc-race-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Slow 3-hour Donchian breakout BTC trading bot: buys cbBTC all-in when the close breaks above the highest high of the previous 179 bars, exits everything on a 1% trailing stop. Dev window (frozen 24h, 1,440 bars): net PnL +$24.72 on $1,000 paper money, 1 round trip, max drawdown 1.22%. See REPORT.md for the full report.

`main.py` uses only the Python standard library, is fully deterministic, and reads bars on stdin / writes orders on stdout per the make.fun bars protocol (`vendor/makefun_bars.py` is the kit's SDK shim, unchanged).

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=j8xhhvbg&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
