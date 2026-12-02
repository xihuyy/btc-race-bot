# BTC race bot — dev-window report

Bot: `main.py` (Python 3.13, stdlib only, vendored `vendor/makefun_bars.py` —
byte-identical copy of the kit SDK). Long only, at most one open position.

## Strategy (3 lines)

Slow 3-hour Donchian breakout: buy all-in when the close breaks above the
highest high of the previous 179 bars by a 0.1% confirmation margin; exit the
whole position on a 1% trailing stop from the highest close since entry.
Otherwise sit in cash. No fixed stop-loss, no take-profit (both tested and
hurt: 1-minute noise trips a tight stop).

## Dev-window results (frozen 24h, 1,440 bars, BTC $58,778 → $60,463, +2.87%)

| metric | value |
|---|---|
| Net PnL | **+$24.72** (+2.47%) — gate needs > $0 |
| Trades | 1 round trip (buy bar 244 @ ~$59,166 → sell bar 1175 @ ~$60,677) |
| Win rate | 1/1 (100% — n=1, read nothing into it) |
| Max drawdown | 1.22% (limit 25%) |
| Net PnL at 2x fees | +$23.49 |

Context: buy-and-hold makes +$25.26 and the house momentum bot +$29.67 on
the same window; the house ema-cross loses −$107.37 on 72 whipsaw trades.
This bot is in the same band as the best house bots, with far fewer trades.

## Why this design

1-minute noise is ~7 bps/min but a full-size round trip costs ~30 bps
(4 bps fee + 2 bps slippage + ~10 bps impact per side), so fast strategies
cannot win — they pay the spread on every flip. Only multi-hour trends pay,
and only with very few trades. The 0.1% margin filters noise breakouts; the
1% trail lets a real trend run and caps the give-back.

## Robustness checks (same bot, other windows)

- Inverted dev window (mirror-image downtrend, −2.87%): **−$5.71**, 1 round
  trip, max DD 1.40% — loses little and still trades, so it meets the
  ≥1-trade guardrail on a down day too.
- 5 block-shuffled windows (same volatility, trends reordered): +$14.87 /
  +$5.69 / +$1.49 / −$5.95 / +$3.68 — never a big loss, worst −$5.95.
- First half / second half of the dev window: +$27.58 / −$3.14 — the profit
  is one big morning trend; the afternoon is roughly flat for this bot.

## Risks

- **One-trade concentration.** The whole dev profit is a single trend. If
  the race day has no 3-hour breakout, the bot may trade once or twice and
  end near $0 — which still ranks well if most bots lose money (top 50 are
  paid whatever the sign), but it will not win a strong up day.
- **Long only.** In a hard downtrend it can only sit in cash or catch small
  bounces; the inverted-window test says that costs ~$6, not ~$30.
- **Dev-window overfit risk is low but real.** Parameters are round numbers
  (180 bars, 0.1%, 1%) and the neighbours (±30 bars, ±0.02% margin, ±0.2%
  trail) give similar results; nothing was tuned to a single bar.
- **Top dev scores (~142) are not the target.** The oracle bound with
  perfect foresight on this window is ~$117–122, so the top of the board is
  likely heavily overfit to the public dev window and will not reproduce on
  the unseen race window. This bot optimises expected race-window PnL
  instead: good upside on up days, small losses on down days.

## Verification

- The simulator (`sim.py`, fill math copied from the harness source) was
  validated against the official `grade-local` on four house baselines —
  exact matches (buy-and-hold +$25.26, momentum +$29.67, ema-cross −$107.37,
  adx-momentum −$40.00, rsi-bollinger −$14.90).
- The real `main.py` was then driven through the actual protocol
  (`protocol_replay.py`: hello + 1,440 batches, exact fill math) twice:
  **+$24.72 both runs, identical order logs — deterministic.**
- `grade-local --driver process` could NOT be run on this Python bot here:
  this VM has Python 3.12 only and no Docker; the grader needs `python3.13`
  on PATH. The code uses nothing version-specific (stdlib, integer math),
  and the protocol replay above is the same check with the same numbers.
  Re-run `grade-local` on a machine with Python 3.13 before submitting.
