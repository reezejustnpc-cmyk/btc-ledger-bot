# BTC Ledger bot — discipline first

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/reezejustnpc-cmyk/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/reezejustnpc-cmyk/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

An entry for [make.fun](https://make.fun)'s **BTC Ledger: Trade 3 Assets, Keep the Most BTC** bounty,
by `reezejustnpc-cmyk` / `btc-ledger-bot`.

## What it does

`main.ts` (Node 22, standard library only) speaks the `agent-fun/btc-ledger/v1` line protocol: one
15-minute candle in on stdin, one decision out. It holds by default and only enters on a
dislocation — an asset down 200 bp against BTC in one candle — with the minimum 20% slice, two
entries at most, leaving at +100 bp, -60 bp or eight candles.

Why: the entry is scored as final BTC times (1 − worst drawdown) and every trade pays 0.3%. On
15-minute bars that fee is larger than the mean-reversion edge it would capture: measured over 4.8
months of the same pools (−0.39 hour-to-hour correlation on ETH, +60 bp after a 100 bp drop) the
edge and the 60 bp round-trip cost are the same size. The kit's momentum baseline fills 430 trades
and scores 0.6335; this bot fills 2 and scores 1.0003.

## Run it

```bash
node --experimental-strip-types main.ts < candles.ndjson
```

Locally graded with the kit's own engine:

```bash
node cli/makefun.mjs grade-local --kit . --bot <this repo> --driver process
```

| Measure | Value |
|---|---|
| score | 1000316569686 pBTC |
| trades | 2 (SOL 2) |
| rejected decisions | 0 of 864 |
| worst drawdown | 548 millionths |

## Files

| File | Role |
|---|---|
| `main.ts` | the bot, and the whole entry |
| `STRATEGY.md` | the one-page reasoning behind the parameters |
| `replay.py` | local replay of the rules, used to measure strategies before writing the bot |
| `.makefun/owner.json` | wallet claim proving the repository belongs to the entrant's account |

MIT licensed. Nothing here trades real money: prices are paper, candles are the house's frozen
recordings.
