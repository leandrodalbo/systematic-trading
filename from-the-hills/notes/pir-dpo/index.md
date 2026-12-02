---
title: "PIRDPO: 7 wins in 10, no stop loss"
description: "Buy after an unusual drop, sell when it recovers. 7 trades in 10 win, no stop loss, but some losses are deep."
date: 2026-12-02T20:00:00Z
picture: chart.png
pictureWidth: 1950
pictureHeight: 1050
pictureAlt: "Two panels, QQQ and BTC, one dot per trade. Most dots sit just above zero. QQQ's few losses stay above −17%; BTC has 9 losses deeper than −10%, the worst −24%."
---

## The question

Does buying the dip work?

## What is PIRDPO and how it works

PIRDPO = the Position In Range of the Detrended Price Oscillator. It works in two steps:

1. **DPO, Detrended Price Oscillator:** how far today's close is from its 20-day average, in %.
   Below 0 = under the average.
2. **PIR, Position In Range:** where today's DPO sits between the lowest and highest DPO of the
   last 20 days. 0 = the furthest below its average in the last 20 days, 100 = the furthest above.

The rule: **buy** when PIRDPO is low, **sell** when it's high.

More on both indicators: [High or low? Five indicators](/concepts/high-or-low/).

## Checked

- QQQ 2016–2026 and BTC 2021–2026, daily prices (Alpaca).
- QQQ: buy below 25, sell above 75.
- BTC: buy below 10, sell above 50. Selling earlier worked better on BTC.
- **No stop loss, no holding-day limit.** A trade is only closed by the sell signal.
- 100,000 account, 10,000 per trade, one trade at a time, no costs.

## What were the results?

| | QQQ | BTC |
|---|---|---|
| Trades | 88 | 74 |
| Winners | 73% | 70% |
| Average win | +3.49% | +4.89% |
| Average loss | −3.98% | −9.27% |
| Worst trade | −16.87% | −24.07% |
| Net profit | +12.80% | +5.05% |
| [CAR](/concepts/reading-a-backtest/) | 1.11% | 0.84% |
| [Max drawdown](/concepts/reading-a-backtest/) | 2.27% | 5.79% |

## Why no stop loss

Most systems use one, so this was tested. The same signals with a 5% stop:

| | 5% stop | No stop |
|---|---|---|
| QQQ | +11.20%, 66% won | +12.80%, 73% won |
| BTC | −3.40%, 39% won | +5.05%, 70% won |

Buying a dip means the price may keep falling for a while. A 5% stop sold many trades just
before they recovered, especially on BTC, where 5% is a normal day.

## Strengths and risks

- **Many wins, a few deep losses.** Most trades end a few % up. BTC loses twice what it wins per
  trade, and its high win rate covers it.
- **No stop is risky.** A single trade lost 17% on QQQ and 24% on BTC.
- **Small edge.** About 1% a year, because only 10% of the account is ever in a trade.

## Limits

- No trading costs.
- Past data. The future may differ.

From Howard Bandy, *Mean Reversion Trading Systems*, chapter 5.

[The script on GitHub](https://github.com/leandrodalbo/systematic-trading/blob/main/implementations/data-analysis/scripts/pir_dpo.py)
