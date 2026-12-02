---
title: "High or low? Five indicators"
description: "Is the price high or low against its own past? Moving average, distance, z-score, position in range and RSI, and how different systems read them."
date: 2026-12-02T18:00:00Z
---

An indicator turns prices into one number. A system's rules use that number to decide a trade,
so the same number can mean "buy" in one system and "sell" in another.

Five indicators, one question: **is the price high or low?**

1. Where is the normal price? The moving average.
2. How far is the price from normal? Distance and z-score.
3. Where is the price compared with recent days? Position in range and RSI.

Two kinds of system read them in opposite ways:

- **Trend following:** high means strong. Buy while the trend is still on.
- **Mean reversion:** low means a dip. Buy it, expecting the price to come back to normal.

## 1. Where is the normal price? The moving average

The average closing price of the last N days, worked out again every day.

- **It lags.** It only knows the past. A [200-day average](/concepts/200-day-average/) that turns
  from up to down is reacting to events within the last 100 days.
- **Trend following:** price above the average = trend up.
- **Mean reversion:** the average is the "mean", the level the price is expected to come back to.
- **Not good for:** creating buy and sell signals on its own.

## 2. How far from normal? Distance and z-score

**Distance from the average** (also called the detrended price oscillator, DPO):

- Distance = close − moving average, often as a percent of the average.
- Below 0: price under its average. Above 0: over it.

Example: 20-day average 100, close 95. Distance = **−5%**.

**[Z-score](/concepts/z-score/):** how unusual the distance is for this ticker. −5% can be normal
for BTC and extreme for SPY.

## 3. Where is the price compared with recent days? Position in range and RSI

Both give a number from 0 to 100. Low = near the bottom of recent days. High = near the top.

**Position in range:** where today's close sits between the lowest and highest close of the
last N days.

- 0 = the lowest close, 100 = the highest.
- Formula: (close − lowest) ÷ (highest − lowest) × 100

Example: last 10 days, lowest 90, highest 110, today 92.
(92 − 90) ÷ (110 − 90) × 100 = **10**: near the bottom.

The stochastic oscillator is the same idea, using each day's high and low instead of the close.
Common levels: below 20 = "oversold", above 80 = "overbought".

**RSI** (relative strength index): of all the moves in the last N days, how much went up?

- 0 = every day was down, 100 = every day was up, 50 = even.
- Formula: 100 × gains ÷ (gains + losses), with losses written without the minus sign.
- The usual form, 100 − 100 ÷ (1 + gains ÷ losses), gives the same number.

Example, RSI(2): yesterday +1, today −3. Gains 1, losses 3.
100 × 1 ÷ (1 + 3) = **25**: mostly down.

Most charting tools smooth the gains and losses (Wilder's method), so their RSI can be a little
different.

**Mean reversion use:** a low RSI alone isn't a trade. In a crash it stays low. A common rule:
buy RSI(2) below 10 only when the price is above its 200-day average.

## Two rules for using any indicator

- **Use %, not prices.** $10 is 10% of $100 but 2% of $500.
- **Check it first.** If the indicator doesn't line up with what the price did next, it doesn't help.
