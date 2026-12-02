"""Donchian breakout bot for the make.fun BTC race (agent-fun/bars-replay/v1).

Strategy: slow 3-hour (180-bar) Donchian high breakout, all-in long, 1% trailing
stop. Long only, at most one open position.

Why this shape: on the 1-minute bars the noise is ~7 bps per minute while a
full-size round trip costs ~30 bps (4 bps fee + 2 bps slippage + ~10 bps price
impact per side at the frozen pool depth), so a fast scalper or a fast EMA
cross can never win: the house ema-cross baseline loses $107 on the dev
window on 72 whipsaw trades. Only multi-hour trends pay, and only with very
few trades. This bot waits for a real breakout (close above the 3-hour high
by a 0.1% confirmation margin, which filters noise breakouts), rides it with
a 1% trailing stop, and otherwise sits in cash. A tight fixed stop-loss was
tested and rejected: 1-minute noise trips it and destroys the trade.
Everything is integer arithmetic, so two runs on the same bars give the same
orders byte for byte; no clock, no random, no network, no files.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK = 180  # bars in the Donchian channel (3 hours of 1-minute bars)
# Entry: close > channel high * 1001/1000 (a 0.1% confirmation margin).
MARGIN_NUM = 1001
MARGIN_DEN = 1000
# Exit: close < peak * 99/100 (a 1.0% trailing stop from the highest close).
TRAIL_NUM = 99
TRAIL_DEN = 100
MAX_SLIPPAGE_BPS = 100  # 1%, same as the house baselines

_highs = []  # rolling window of the last LOOKBACK bar highs (ints, oldest first)
_peak = 0  # highest close since entry; 0 while flat


def on_batch(state, batch):
    global _peak
    bar = None
    for b in batch["bars"]:
        if b["symbol"] == SYMBOL:
            bar = b
            break
    if bar is None:
        return []  # no CBBTC bar this minute: nothing to decide on
    close = int(bar["c"])
    _highs.append(int(bar["h"]))
    if len(_highs) > LOOKBACK:
        _highs.pop(0)

    held = state.positions.get(SYMBOL)
    if held is not None:
        if close > _peak:
            _peak = close
        if close * TRAIL_DEN < _peak * TRAIL_NUM:
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    if state.warming_up:
        return []  # warm-up bars build history; orders on them are rejected
    if len(_highs) == LOOKBACK and state.cash >= 1_000_000:
        channel_high = max(_highs[:-1])  # previous 179 bars, not this one
        if close * MARGIN_DEN > channel_high * MARGIN_NUM:
            _peak = close
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": state.cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
