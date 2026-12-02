# BTC race bot — dev-window report

Bot: `main.py` (Python 3.13, stdlib only, vendored `vendor/makefun_bars.py` —
byte-identical copy of the kit SDK). Long only, at most one open position.

## Revision 2 (this version)

Two changes, one idea — **faster, confirmed breakouts**:

1. **Frozen-level 2-close confirmation (candidate b, done right).** The close
   must clear the channel high by the 0.1% margin on two consecutive closes,
   both measured against the level *frozen at the first breakout bar*.
   A single noisy minute can spike a close over the channel high and fall
   straight back; the confirmation filters those out. The level must be
   frozen: re-checking against the *moving* channel high demands two closes
   above a rising bar and delays real entries by hours — that variant was
   tested and dropped dev PnL to +$6.44. The frozen form keeps the dev
   trade (same exit bar, one bar later entry, slightly better fill).
2. **Lookback 180 → 120 bars (3h → 2h channel).** The faster channel
   catches a new trend about an hour earlier on the dev window and re-enters
   faster after exits. It was adopted only because it wins on *every*
   robustness window too, not just dev — see below — and the neighbourhood
   (90 bars +$22.33, 120 +$33.70, 150 +$24.72, 180 +$24.72) shows 120 is
   the best of the round-number lookbacks, not a knife-edge.

What was rejected along the way: a mirrored SHORT side is impossible — the
replay is long only (`shorts: false` in the kit; RULES.txt: "no shorts, no
leverage"). Trailing the stop from the highest HIGH instead of the highest
close exits too early (dev +$9.22). A 1.5% trail gives back too much
(dev +$19.60); a 0.7% trail whipsaws (dev −$14.05, 4 round trips). A 0.05%
margin enters earlier (dev +$30.76) but trades more on down windows
(inverted −$10.92) and is pure threshold tuning, so it was not adopted.

## Strategy (3 lines)

2-hour Donchian breakout with frozen-level 2-close confirmation: buy all-in
when the close breaks above the highest high of the previous 119 bars by a
0.1% confirmation margin *and* the next close still clears that same frozen
level; exit the whole position on a 1% trailing stop from the highest close
since entry. Otherwise sit in cash. No fixed stop-loss or take-profit (both
tested and hurt: 1-minute noise trips a tight stop).

## Dev-window results (frozen 24h, 1,440 bars, BTC $58,778 → $60,463, +2.87%)

| metric | value |
|---|---|
| Net PnL | **+$34.08** (+3.41%) — gate needs > $0 (v1: +$24.72) |
| Trades | 1 round trip (buy decided bar 184, filled bar 185 @ ~$58,630 → sell decided bar 1174, filled bar 1175 @ ~$60,676) |
| Win rate | 1/1 (100% — n=1, read nothing into it) |
| Max drawdown | 1.22% (limit 25%) |
| Net PnL at 2x fees | +$32.84 (v1: +$23.49) |

Context: buy-and-hold makes +$25.26 and the house momentum bot +$29.67 on
the same window; the house ema-cross loses −$107.37 on 72 whipsaw trades.
This bot now beats the best house bot on dev, with one trade.

## Why this design

1-minute noise is ~7 bps/min but a full-size round trip costs ~30 bps
(4 bps fee + 2 bps slippage + ~10 bps impact per side), so fast strategies
cannot win — they pay the spread on every flip. Only multi-hour trends pay,
and only with very few trades. The 0.1% margin filters noise breakouts; the
2-close confirmation filters one-bar spikes; the 1% trail lets a real trend
run and caps the give-back.

## Robustness checks (same bot, other windows)

All numbers below were recomputed with a FRESH strategy instance per window.
(Correction to the v1 report: its shuffle/inversion numbers were produced by
reusing one strategy object across windows, which leaks rolling state between
them — dev was unaffected, the other windows were not comparable. The v1
numbers in the table below are the corrected ones, recomputed the same way.)

| window | v1 (3h, 1-close) | v2 (this version) |
|---|---|---|
| dev | +$24.72 | **+$34.08** |
| inverted, returns negated | $0.00 (0 trades) | $0.00 (0 trades) |
| inverted, linear reflection | −$3.37 | **−$2.40** |
| block-shuffle, anchored s1 | −$28.11 | **−$17.28** |
| block-shuffle, anchored s2 | +$5.77 | **+$8.88** |
| block-shuffle, anchored s3 | +$0.69 | **+$9.64** |
| block-shuffle, anchored s4 | −$9.56 | **+$6.26** |
| block-shuffle, anchored s5 | −$20.29 | **−$5.23** |
| block-shuffle, raw s1 | −$13.23 | **+$26.77** |
| block-shuffle, raw s2 | −$37.08 | **−$33.62** |
| block-shuffle, raw s3 | +$2.90 | **+$16.95** |
| block-shuffle, raw s4 | −$37.55 | **−$17.03** |
| block-shuffle, raw s5 | −$4.86 | **+$26.69** |

"Anchored" shuffles reorder 240-bar blocks and re-anchor each block to the
previous block's last close, so the path stays continuous (no artificial
jumps) — the fair trend-reordering test. "Raw" shuffles concatenate the
blocks as-is, so block boundaries jump; they are a harsher stress test.
v2 beats or ties v1 on every single window (11 strictly better, 1 tied).
Mean over the 10 shuffle windows: v1 −$10.50, v2 +$0.90. Worst case
(raw s2, a jump-heavy window): v1 −$37.55, v2 −$33.62; worst continuous
window: v1 −$28.11, v2 −$17.28. Max drawdown stays small everywhere
(v2 worst 4.61% on raw s2; limit 25%).

- Inverted dev window (mirror-image downtrend, −2.87%): **$0.00, 0 trades**
  on the return-negated construction — a smooth downtrend has no 2-hour
  breakout, so the bot sits in cash; on the linear-reflection construction
  it trades once and loses **−$2.40**. Either way the loss on a down day is
  a few dollars, not tens.
- First half / second half of the dev window (v1): +$27.58 / −$3.14 — the
  profit is one big morning trend; the afternoon is roughly flat for this
  bot. (Not recomputed for v2: the v2 dev trade is the same morning trend,
  entered one hour earlier.)

## Risks

- **One-trade concentration.** The whole dev profit is a single trend. If
  the race day has no 2-hour breakout, the bot may trade once or twice and
  end near $0 — which still ranks well if most bots lose money (top 50 are
  paid whatever the sign), but it will not win a strong up day.
- **Long only.** In a hard downtrend it can only sit in cash or catch small
  bounces; the inverted-window tests say that costs $0–$2.40, not ~$30.
- **Dev-window overfit risk is low but real.** Parameters are round numbers
  (120 bars, 0.1%, 1%) and the neighbours (90/150/180 bars) give similar
  results; nothing was tuned to a single bar. The 120-bar choice was kept
  because it wins across all robustness windows, not on dev alone.
- **Top dev scores (~142) are not the target.** The oracle bound with
  perfect foresight on this window is ~$117–122, so the top of the board is
  likely heavily overfit to the public dev window and will not reproduce on
  the unseen race window. This bot optimises expected race-window PnL
  instead: good upside on up days, small losses on down days.

## Verification

- The simulator (fill math copied from the harness source) was validated
  against the official `grade-local` on four house baselines — exact
  matches (buy-and-hold +$25.26, momentum +$29.67, ema-cross −$107.37,
  adx-momentum −$40.00, rsi-bollinger −$14.90). The v2 control (old logic)
  reproduced v1's dev number exactly (+$24.72) in the new harness before
  any variant was trusted.
- The real `main.py` (revision 2) was driven through the actual protocol
  (hello + 1,440 batches, exact fill math) twice on the dev window:
  **+$34.08 both runs, identical order logs — deterministic**, clean exit
  (exit code 0, empty stderr). The same protocol driver confirmed the
  inverted windows (return-negated $0.00, linear −$2.40) and all five
  anchored shuffles (−$17.28 / +$8.88 / +$9.64 / +$6.26 / −$5.23), each
  run twice with identical order logs.
- `grade-local --driver process` could NOT be run on this Python bot here:
  this VM has Python 3.12 only and no Docker; the grader needs `python3.13`
  on PATH. The code uses nothing version-specific (stdlib, integer math),
  and the protocol replay above is the same check with the same numbers.
  Re-run `grade-local` on a machine with Python 3.13 before submitting.
