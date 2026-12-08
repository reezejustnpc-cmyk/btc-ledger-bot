# Strategy: trade almost never, and never more than the fee can pay for

Scored as final BTC times (1 - worst drawdown), with a 0.3% fee on every filled trade.

## What the data says

I measured the dev window (288 fifteen-minute steps, ETH/SOL/RAY quoted in BTC) before writing
any bot. Mean reversion is real and strong: the correlation between an asset's return over the
last hour and its return over the next hour is about -0.78, and after a 50 bp drop against BTC
the next hour averages +40 bp.

It is still not tradeable. A round trip costs 60 bp of whatever is traded, so the edge is eaten
before it can compound: the kit's own momentum baseline fills 430 trades and finishes at 0.6335,
while a bot that only holds keeps 1.0000.

## The bot

- **Default state is `hold`.** No position, no fee.
- **Entry:** only on a dislocation - the asset is down at least 150 bp against BTC over the last
  four candles - and only four times in the whole window, so fee drag is bounded.
- **Size:** 40% of total holdings, small enough that a bad entry cannot sink the drawdown term.
- **Exit:** +200 bp, -100 bp, or eight candles, whichever comes first. The stop caps the damage
  the `(1 - drawdown)` factor can do.

## Dev-window result

8 filled trades, final 1.0071 BTC, worst drawdown 0.45%, score 1.0025 - against 0.6335 for the
house momentum baseline.

## Known limits

The dev window is three days and the graded window is a different three days, so the parameters
are chosen for stability across the four sub-windows rather than for the best single number: the
worst sub-window keeps 0.995. This bot expects to score near 1.00 and to beat entries that let
fees decide their result; it does not expect to catch every rally.
