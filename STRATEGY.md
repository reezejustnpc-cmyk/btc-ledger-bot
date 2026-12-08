# Strategy: the fee is the opponent

Scored as final BTC times (1 - worst drawdown), with 0.3% paid on every filled trade. The window
is 288 fifteen-minute candles of ETH, SOL and RAY quoted in BTC.

## What the data says

Before writing a line of the bot I measured the market it trades: 4.8 months of the same pools the
grader cuts candles from (cbBTC/USDC, WETH/SOL, SOL/USDC, RAY/USDC), pulled at 15-minute
resolution and quoted as each asset against BTC.

Mean reversion is real and it is strong. The correlation between an asset's last-hour return and
its next-hour return is -0.39 for ETH and -0.32 for SOL, and it holds at every horizon I tried.
After a 100 bp drop against BTC, the next hour averages +60 bp and wins 84% of the time.

It still does not pay. A round trip costs 60 bp of whatever is traded, so the edge and the fee are
the same size and the house keeps the difference. Replayed over 34 non-overlapping three-day
windows, the best of 1,944 parameter combinations averaged 0.9958, and only 2 of the 34 windows
beat 1.000. The kit's own momentum baseline, which fills 430 trades, finishes at 0.6335.

## The bot

- **Default state is `hold`.** No position, no fee.
- **Entry:** only on a sharp dislocation - the asset is down 200 bp against BTC in one candle -
  which is rare and violent enough that the bounce can outrun the fee.
- **Size:** the minimum 20% slice, so one bad entry cannot sink the drawdown term.
- **Exit:** +100 bp, -60 bp, or eight candles. The tight stop is the point: the score multiplies
  the whole window by (1 - worst drawdown), so a small cut costs less than a wide one left open.
- **Two entries at most.** The window is 72 hours; more than that is the fee compounding.

## Result on the practice window

2 filled trades, final 1.00087 BTC, worst drawdown 0.055%, score 1.000317 - against 0.6335 for
the house momentum baseline, and graded byte-for-byte reproducible by the kit's own engine.

## Known limits

The practice window is three days and the graded window is a different three days, so the
parameters were chosen for the mean over 34 real windows rather than for the best single number.
This bot expects to score near 1.00; it does not expect to catch a rally, and it cannot beat the
fee on a quiet week. It is built to be ranked, not to gamble: entries that trade often finish
below it, and that is the whole of its edge.
