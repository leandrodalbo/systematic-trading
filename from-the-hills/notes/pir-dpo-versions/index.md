---
title: "BTC PIRDPO: CAR25 −1.10% to 2.75%"
description: "Buying BTC dips only above the 200-day average halved the drawdown. The same idea with ATR didn't help QQQ."
date: 2026-12-05T20:00:00Z
picture: chart.png
pictureWidth: 1950
pictureHeight: 1050
pictureAlt: "Bar chart of CAR25 for four versions. QQQ: 2.65% as it is, 2.14% with the ATR filter. BTC: −1.10% as it is, 2.75% with the 200-day average filter."
---

## The question

The [PIRDPO system](/notes/pir-dpo/) buys dips, with no stop loss, and some of its losses are
deep. Does one entry filter make it better?

## The filters

An entry filter is a second rule that must also be true before buying. It never sells.

- **QQQ: ATR rank 50 or higher.** ATR (average true range) is how much the price moves in a day,
  as a % of the price, averaged over 14 days. ATR rank is where today's ATR sits among the last
  100 days: 0 = the calmest, 100 = the busiest. Bandy: buying dips works best when prices move
  a lot.
- **BTC: close above its [200-day average](/concepts/200-day-average/).** BTC's losses came mostly
  from long falls (2022 and 2026), when it stayed under its average for months.

One filter per ticker, picked before seeing the results.

## Checked

- Same data and levels as the PIRDPO note: QQQ buy below 25, sell above 75; BTC buy below 10,
  sell above 50.
- Both versions of a ticker start on the day the filter is ready (QQQ: day 113, BTC: day 200), so
  they trade over the same days. That's why "as it is" has a few trades fewer than the PIRDPO note.
- 100,000 account, 10,000 per trade, one trade at a time, no costs.
- Then the [max size and CAR25](/concepts/position-size/) from those trades: a drawdown of no more
  than 10% in 3 futures out of 4.
- **Better**, decided before the test: CAR25 at least 1 point higher, worst trade no worse, at
  least 30 trades.

## What were the results?

| | QQQ | QQQ + ATR | BTC | BTC + MA 200 |
|---|---|---|---|---|
| Trades | 86 | 59 | 69 | 41 |
| Winners | 73% | 71% | 70% | 71% |
| Average win | +3.50% | +3.58% | +4.51% | +5.03% |
| Average loss | −4.00% | −3.44% | −8.74% | −4.94% |
| Worst trade | −16.87% | −16.87% | −24.07% | −20.52% |
| [CAR](/concepts/reading-a-backtest/) | 1.16% | 0.84% | 0.60% | 1.56% |
| [Max drawdown](/concepts/reading-a-backtest/) | 2.27% | 2.58% | 5.89% | 2.75% |
| [Max size](/concepts/position-size/) | 45% | 60% | 15% | 35% |
| [CAR25](/concepts/position-size/) | 2.65% | 2.14% | −1.10% | 2.75% |

## What the data said

- **BTC: better.** The filter removed 9 losers, about −1,380 each, and 19 small winners, about
  +370 each. The average loss almost halved, and so did the max drawdown. CAR25 went from
  −1.10% to 2.75%.
- **QQQ: not better.** The filter removed 21 winners and only 6 losers. The worst trade
  (−16.87%) is still there: it came on a busy day, the kind the filter lets through. The max
  size went up, but with fewer trades the account grows more slowly: CAR25 fell to 2.14%.
- Both filters cut the time in the market by about 40%.

## Limits

- **A hint, not proof.** The PIRDPO levels were picked on this same data.
- **Hindsight on BTC.** Its filter was picked knowing its losses came from 2022 and 2026, which
  are in the test.
- **Few trades.** 41 for BTC with the filter, just over the 30 needed.
- No trading costs.

Next: the same BTC filter on data it hasn't seen.

From Howard Bandy, *Mean Reversion Trading Systems*, chapters 2 and 8.

[The script on GitHub](https://github.com/leandrodalbo/systematic-trading/blob/main/implementations/data-analysis/scripts/pir_dpo.py)
