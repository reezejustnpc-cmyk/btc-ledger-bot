// BTC Ledger entry: a discipline-first bot for the make.fun btc-ledger/v1 protocol.
//
// The score is final BTC times (1 - worst drawdown), and every trade pays 0.3%. On 15-minute
// bars that fee is larger than the mean-reversion edge it would try to capture, so the bot
// trades rarely and small: it waits for a sharp dislocation (an asset down 2% against BTC in a
// single candle), buys the minimum 20% slice, and leaves at +1%, -0.6% or eight candles,
// whichever comes first. Two entries at most over the whole window; the rest of the time it
// holds. The parameters were picked on 34 non-overlapping three-day windows of real pool
// history (August to December), not on the practice window.
//
// In:  {"asset":"ETH","t":<ms>,"open":"…","high":"…","low":"…","close":"…","volume":"0"}
// Out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}

import { createInterface } from "node:readline";

const LOOK = 1;          // candles of history for the dislocation test
const DROP_BP = 200;     // enter when the asset is down 2.00% against BTC over LOOK candles
const SIZE_PCT = 20;     // spend the minimum slice: 20% of total holdings
const HOLD_MAX = 8;      // give up after 8 candles
const TAKE_BP = 100;     // leave at +1.00%
const STOP_BP = 60;      // leave at -0.60%
const MAX_ENTRIES = 2;   // two entries at most, so the fee can never decide the window

interface Candle {
  asset: string;
  t: number;
  open: string;
  high: string;
  low: string;
  close: string;
  volume: string;
}

interface Position {
  entryLine: number;
  entryPrice: number;
}

const closes = new Map<string, number[]>();
const positions = new Map<string, Position>();
const line = new Map<string, number>();
let entries = 0;
let step = 0;

function bp(from: number, to: number): number {
  if (from <= 0) return 0;
  return Math.trunc(((to - from) * 10000) / from);
}

function decide(candle: Candle): string {
  const a = candle.asset;
  const close = Number(candle.close);
  step += 1;
  line.set(a, step);

  const hist = closes.get(a) ?? [];
  hist.push(close);
  closes.set(a, hist);

  const held = positions.get(a);
  if (held) {
    const move = bp(held.entryPrice, close);
    const age = step - held.entryLine;
    if (move >= TAKE_BP || move <= -STOP_BP || age >= HOLD_MAX) {
      positions.delete(a);
      return JSON.stringify({ action: "sell", pct: 100 });
    }
    return JSON.stringify({ action: "hold" });
  }

  if (entries < MAX_ENTRIES && hist.length > LOOK) {
    const past = hist[hist.length - 1 - LOOK]!;
    if (bp(past, close) <= -DROP_BP) {
      entries += 1;
      positions.set(a, { entryLine: step, entryPrice: close });
      return JSON.stringify({ action: "buy", pct: SIZE_PCT });
    }
  }
  return JSON.stringify({ action: "hold" });
}

const rl = createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", (text: string) => {
  if (!text) return;
  let out: string;
  try {
    out = decide(JSON.parse(text) as Candle);
  } catch {
    out = JSON.stringify({ action: "hold" });
  }
  process.stdout.write(out + "\n");
});