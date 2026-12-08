"""Backtest harness for the btc-ledger protocol on real pool history.

Aligns BTC, ETH, SOL, RAY 15-minute closes on common timestamps, quotes the alts in BTC,
and replays strategies over consecutive 288-step windows (the length of the graded window).
"""
import json, os, statistics

HIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hist")
P = 10 ** 12
FEE = 9970


def load(assets=("ETH", "SOL", "RAY")):
    series = {}
    for a in ("BTC",) + tuple(assets):
        raw = json.load(open(f"{HIST}/{a}.json"))
        series[a] = {int(r[0]): float(r[4]) for r in raw}  # [ts, o, h, l, c, v]
    common = set(series["BTC"])
    for a in assets:
        common &= set(series[a])
    rows = []
    for ts in sorted(common):
        b = series["BTC"][ts]
        row = {"ts": ts}
        for a in assets:
            row[a] = int(series[a][ts] / b * P)
        rows.append(row)
    return rows


def windows(rows, n=288):
    return [rows[i:i + n] for i in range(0, len(rows) - n + 1, n)]


def run(strategy, rows, **kw):
    """strategy(asset, hist, holding, ctx, i) -> ('buy', pct) | ('sell', pct) | None"""
    btc = P
    pos = {}
    close = {}
    pending = {}
    peak = P
    dd = 0.0
    trades = 0
    assets = tuple(k for k in rows[0] if k != "ts")
    hist = {a: [] for a in assets}
    ctx = {}
    for i, row in enumerate(rows):
        for a in assets:
            px = row[a]
            if a in pending:
                act, pct = pending.pop(a)
                eq = btc + sum(q * close[x] // P for x, q in pos.items() if x in close)
                if act == "buy":
                    spend = eq * pct // 100
                    if spend <= btc:
                        q = (spend * FEE // 10000) * P // px
                        if q > 0:
                            btc -= spend
                            pos[a] = pos.get(a, 0) + q
                            trades += 1
                            ctx[a] = {"i": i, "px": px}
                else:
                    held = pos.get(a, 0)
                    if held > 0:
                        amt = min((eq * pct // 100) * P // px, held)
                        if amt > 0:
                            btc += (amt * px // P) * FEE // 10000
                            pos[a] = held - amt
                            if pos[a] == 0:
                                pos.pop(a)
                                ctx.pop(a, None)
                            trades += 1
            close[a] = px
            hist[a].append(px)
            dec = strategy(a, hist[a], a in pos, ctx, i, **kw)
            if dec:
                pending[a] = dec
        eq = btc + sum(q * close[x] // P for x, q in pos.items())
        peak = max(peak, eq)
        dd = max(dd, 1 - eq / peak)
    fin = btc + sum(q * close[x] // P for x, q in pos.items())
    return (fin / P) * (1 - dd), fin / P, dd, trades


def summary(scores):
    s = sorted(scores)
    n = len(s)
    return {
        "n": n,
        "mean": round(statistics.mean(s), 4),
        "min": round(s[0], 4),
        "p25": round(s[max(0, n // 4)], 4),
        "median": round(s[n // 2], 4),
        "p75": round(s[min(n - 1, 3 * n // 4)], 4),
        "max": round(s[-1], 4),
        "win_rate": round(100 * sum(1 for x in s if x > 1.0) / n, 1),
    }
