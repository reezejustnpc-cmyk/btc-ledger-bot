#!/usr/bin/env python3
"""Local replay of the make.fun BTC-ledger rules (agent-fun/btc-ledger/v1).

Reads the kit's dev candles, drives a bot over stdin/stdout exactly as the
house harness does, and scores it: final BTC x (1 - max drawdown).
Rules mirrored from RULES.txt of u-elha-btc-ledger-trade-14-assets-keep-the-most.
"""
import gzip, json, subprocess, sys, os
from decimal import Decimal

P = 10**12
FEE_NUM, FEE_DEN = 9970, 10000
START = 1_000_000_000_000

KIT = os.path.expanduser("~/makefun/kits/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-kit")


def load(sym):
    rows = []
    with gzip.open(f"{KIT}/dataset/candles/{sym}.ndjson.gz", "rt") as f:
        for line in f:
            d = json.loads(line)
            rows.append({k: (int(v) if k not in ("t", "samples", "first_slot", "last_slot") else int(v)) for k, v in d.items()})
    return rows


SCALE = {"BTC": 5, "ETH": 6, "SOL": 7, "RAY": 9}


def steps():
    btc = {c["t"]: c for c in load("BTC")}
    uni = ["ETH", "SOL", "RAY"]
    per = {s: {c["t"]: c for c in load(s)} for s in uni}
    out = []
    for t in sorted(btc):
        b = btc[t]
        row = []
        for s in uni:
            a = per[s].get(t)
            if not a:
                continue
            # pBTC per whole asset unit, exact: a_int * 10^(12 + s_b - s_a) // b_int
            shift = 12 + SCALE["BTC"] - SCALE[s]
            def q(num, den):
                return num * 10**shift // den if shift >= 0 else num // (den * 10**(-shift))
            row.append({
                "asset": s, "t": t,
                "open": str(q(a["o"], b["o"])), "high": str(q(a["h"], b["l"])),
                "low": str(q(a["l"], b["h"])), "close": str(q(a["c"], b["c"])),
                "volume": "0",
            })
        if row:
            out.append(row)
    return out


class Book:
    def __init__(self):
        self.btc = START
        self.pos = {}      # asset -> qty (1e-12 units)
        self.close = {}    # asset -> latest close price (pBTC/unit)
        self.pending = {}  # asset -> (action, pct)
        self.curve = []
        self.trades = 0
        self.dd_peak = START
        self.dd = 0.0

    def total(self):
        v = self.btc
        for a, q in self.pos.items():
            v += q * self.close.get(a, 0) // P
        return v

    def mark(self):
        e = self.total()
        self.curve.append(e)
        if e > self.dd_peak:
            self.dd_peak = e
        if self.dd_peak > 0:
            self.dd = max(self.dd, 1 - e / self.dd_peak)

    def fill_pending(self, candle):
        a = candle["asset"]
        if a not in self.pending:
            return
        act, pct = self.pending.pop(a)
        op = int(candle["open"])
        e = self.total()  # E before fill, at latest closes
        if act == "buy":
            spend = e * pct // 100
            reserved = sum((self.total() * p2 // 100) for (a2, p2) in [])  # single pending per asset
            if spend > self.btc - reserved:
                return
            qty = (spend * FEE_NUM // FEE_DEN) * P // op if op > 0 else 0
            if qty <= 0:
                return
            self.btc -= spend
            self.pos[a] = self.pos.get(a, 0) + qty
            self.trades += 1
        else:
            held = self.pos.get(a, 0)
            if held <= 0:
                return
            amount = (e * pct // 100) * P // self.close.get(a, op) if self.close.get(a) else 0
            amount = min(amount, held)
            if amount <= 0:
                return
            proceeds = (amount * op // P) * FEE_NUM // FEE_DEN
            self.btc += proceeds
            self.pos[a] = held - amount
            if self.pos[a] == 0:
                del self.pos[a]
            self.trades += 1

    def decide(self, a, act, pct=None):
        if act in ("buy", "sell") and pct:
            self.pending[a] = (act, pct)


def run(bot_cmd):
    proc = subprocess.Popen(bot_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
    book = Book()
    st = steps()
    for row in st:
        for c in row:
            book.fill_pending(c)
            book.close[c["asset"]] = int(c["close"])
            proc.stdin.write(json.dumps({k: c[k] for k in ("asset", "t", "open", "high", "low", "close", "volume")}, separators=(",", ":")) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline()
            act, pct = "hold", None
            try:
                d = json.loads(line)
                action = d.get("action")
                if action in ("buy", "sell"):
                    n = d.get("pct")
                    if isinstance(n, (int, float)) and float(n).is_integer() and 20 <= int(n) <= 100:
                        act, pct = action, int(n)
            except Exception:
                pass
            book.decide(c["asset"], act, pct)
        book.mark()
    proc.stdin.close()
    final = book.total()
    return {"final_btc": final / P, "max_dd": round(book.dd, 6), "score": round((final / P) * (1 - book.dd), 6),
            "trades": book.trades, "lines": sum(len(r) for r in st)}


if __name__ == "__main__":
    cmd = sys.argv[1:] or ["node", "--experimental-strip-types",
                           f"{KIT}/baselines/momentum/main.ts"]
    print(json.dumps(run(cmd), indent=1))
