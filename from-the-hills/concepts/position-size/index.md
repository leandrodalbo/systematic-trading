---
title: Position size and CAR25
description: "How much of your account to put in each trade, and how much it can grow at that size."
date: 2026-12-05T18:00:00Z
---

A backtest lists the trades a system would have made in the past. It doesn't say how much of
your account to put in each one. Once you know how much risk you can accept, can you work out the
position size for future trades?

New to CAR and max drawdown? Start with [reading a backtest](/concepts/reading-a-backtest/).

## What is the position size?

The percentage of your account that goes into each trade.

Example: you have 100,000 and put 45% in a trade. That's 45,000. If the trade falls 4%, you
lose 1,800.

## How do you find the right position size?

First, decide the biggest loss you're OK to accept. Let's say 10% of the account.

1. Put all the backtest's trades in a bag.
2. Pick trades from the bag at random until you have 2 years of them. That's one possible future.
3. Create 10,000 possible futures.
4. Run them with 100% of the account in each trade.
5. Do more than 1 in 4 futures lose over 10%? Then the size is too big.
6. Repeat with 95%, then 90%, and so on.
7. The first size that doesn't lose more than you accept is the position size.

## CAR25

How much the account grows in a year, in a bad but normal future.

Sort the 10,000 futures from worst to best. Take future number 2,500. Its yearly growth is
CAR25. 2,500 futures (25%) did worse.

Why 25? It's cautious. The middle one (CAR50) is too hopeful, and the very worst is too rare to
plan around.

## Example

- **QQQ:** position size **45%**, CAR25 **2.65%** a year.
- **BTC:** position size **15%**, CAR25 **−1.10%** a year. Even with a small size, it loses money
  too often.

## Where it's used

- [BTC PIRDPO: CAR25 −1.10% to 2.75%](/notes/filtered-pir-dpo/)

From Howard Bandy, *Mean Reversion Trading Systems*, chapters 2 and 8.
