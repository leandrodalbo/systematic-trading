---
title: Position size and CAR25
description: "How big each trade can be for a set risk, and the growth to expect at that size."
date: 2026-12-05T18:00:00Z
---

A backtest says which trades a system makes. It doesn't say how much of the account to put in
each one. Position size answers that, from the backtest's trades and the risk the trader accepts.

Terms from Howard Bandy, *Mean Reversion Trading Systems*, chapters 2 and 8. CAR and max drawdown
are explained in [reading a backtest](/concepts/reading-a-backtest/).

## Position size

The part of the account put into each trade, as a %.

- **Money in the trade, not money lost.** At 45%, an account of 100,000 buys 45,000. If the
  trade falls 4%, the account loses 1,800: **1.8%**.
- Each trade uses that % of the account as it is then, so gains and losses build on each other.
- It is separate from the system: the system says when to buy and sell, the size says how much.

## Risk tolerance

The drawdown accepted, and how sure to be of staying inside it. Each trader sets their own.

Here: a drawdown of no more than **10%** over the next 2 years, in **3 futures out of 4**. So a
1 in 4 chance of a fall over 10% is accepted.

## Finding the max size

1. Put the backtest's trades in a bag.
2. Draw them at random, with repeats, to make **10,000** possible futures of 2 years. Each one has
   as many trades as the system makes in 2 years.
3. Work out the max drawdown of each future. Falls inside a trade count, from the daily closes.
4. Try sizes from 100% down, in steps of 5%. The first one where 3 futures out of 4 stay under
   10% drawdown is the max size.

No borrowed money, so 100% is the top.

## CAR25

The yearly growth (CAR) that 3 futures out of 4 beat, at the max size.

- **Cautious on purpose:** it reads a poor-but-normal future, not the average one.
- **Same risk for everyone:** every system is sized to the same drawdown limit, so a higher CAR25
  means more growth for the same risk. Bandy uses it to compare systems.
- **It counts how often a system trades.** Few trades in 2 years means slow growth, even with good
  trades.

## Example

The [PIRDPO system](/notes/pir-dpo/), backtest run on 5 December 2026:

- **QQQ, 2016–2026:** max size **45%**, CAR25 **2.65%** a year.
- **BTC, 2021–2026:** max size **15%**, CAR25 **−1.10%** a year. Even at a small size, more than 1
  future in 4 loses money.

At 45%, QQQ's largest loss (about −17% of the trade) would cost about **7.6%** of the account.

## Limits

- **Only as good as the trades in the bag.** These levels were picked on the same data, so the
  trades look better than real ones will. Read the max size as an upper limit.
- **No costs:** fees, spread and slippage aren't counted.
- **Only the past:** a crash bigger than any in the data can't come out of the bag.
- **It changes:** each new trade goes in the bag, and the size is worked out again.
