---
title: "High or low? Five indicators"
description: "Is the price high or low against its own past? Moving average, distance, z-score, position in range and RSI, and how different systems read them."
date: 2026-12-02T18:00:00Z
---

An indicator turns prices into one number a rule can use. It doesn't decide the trade: the
system's rule does. The same number can mean "buy" to one system and "wait" to another.

The five here answer one question: **is the price high or low compared with its own past?**

1. Where is normal? The moving average.
2. How far is the price from normal? Distance and z-score.
3. Where is the price against recent days? Position in range and RSI.

Two kinds of system read them in opposite ways:

- **Trend following:** high means strong. Buy what keeps going up.
- **Mean reversion:** low means stretched. Buy the dip, expecting it to come back to normal.

Ideas from Howard Bandy, *Mean Reversion Trading Systems*, chapter 5. The numbers below are
small made-up examples to show the maths.

## 1. Where is normal? The moving average

The average closing price of the last N days, worked out again every day.

- **It lags.** It only knows the past. A [200-day average](/concepts/200-day-average/) that turns
  from up to down is reacting to the last 100 days or so.
- **Trend following:** price above the average = trend up.
- **Mean reversion:** the average is the "mean", the level the price is expected to come back to.
- **Not good for:** buy and sell signals on its own. Bandy's tests of two averages crossing made
  little profit.

## 2. How far from normal? Distance and z-score

**Distance from the average** (Bandy: detrended price oscillator):

- Distance = close − moving average, often as a percent of the average.
- Below 0: price under its average. Above 0: over it.

Example: 20-day average 100, close 95. Distance = **−5%**.

**[Z-score](/concepts/z-score/):** the same distance, counted in the price's own typical moves
(std devs) instead of percent. −5% can be a normal day for one ticker and extreme for another.
The z-score puts them on the same scale.

## 3. Where against recent days? Position in range and RSI

Both give a number from 0 to 100. Low = the price is near the bottom of its recent days. High =
near the top.

**Position in range** (the stochastic oscillator, done on price):

- Where today's close sits between the lowest and highest close of the last N days.
- (close − lowest) ÷ (highest − lowest) × 100
- 0 = the lowest of the window, 100 = the highest. Common levels: below 20 "oversold", above 80
  "overbought".

Example: last 10 days, lowest 90, highest 110, today 92.
(92 − 90) ÷ (110 − 90) × 100 = **10**. Near the bottom of the range.

**RSI** (relative strength index):

- Of all the movement in the last N days, how much went up?
- RSI = 100 × gains ÷ (gains + losses). Losses counted as positive numbers.
- The usual form, 100 − 100 ÷ (1 + gains ÷ losses), gives the same number.
- All up = 100. All down = 0. Even split = 50.

Example, RSI(2): yesterday +1, today −3. 100 × 1 ÷ (1 + 3) = **25**.

Most charting tools smooth the gains and losses (Wilder's method), so their RSI can differ a
little from the simple form.

**Mean reversion use:** RSI(2) below 10 is a well-known entry: the last two days were almost all
down. But in a strong fall, both numbers can stay low for a long time, so a low number alone is
not a trade. That's why the moving average comes first: these dips are bought only when the price
is above its 200-day average.

## Two rules for using any indicator

**Use % changes, not prices.** A $10 rise from $100 is 10%. From $500 it's 2%. Over the years
prices move a lot, so percent keeps old and new days on the same scale. Bandy calls data like
this "stationary": its mean and spread stay about the same over time.

**Check the indicator before trusting it.** Put the indicator value on one axis and what the
price did over the next few days on the other. If the values don't line up with the moves that
came next, the indicator doesn't help, however good it looks on a chart.
