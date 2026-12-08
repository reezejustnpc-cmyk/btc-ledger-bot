import json, time, urllib.request, os, sys

POOLS = {
    "BTC": "HxA6SKW5qA4o12fjVgTpXdq2YnZ5Zv1s7SB4FFomsyLM",
    "ETH": "HktfL7iwGKT5QHjywQkcDnZXScoh811k7akrMZJkCcEF",
    "SOL": "58oQChx4yWmvKdwLLZzBi4ChoCc2fqCUWBkwMihLYQo2",
    "RAY": "6UmmUiYoBjSrhakAobJw8BvkmJtDVxaeBtbt7rxWo1mg",
}
OUT = "/home/agentuser/makefun/work/btc-ledger/hist"
os.makedirs(OUT, exist_ok=True)


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            print("retry", attempt, e, flush=True)
            time.sleep(8 * (attempt + 1))
    return None


for name, pool in POOLS.items():
    path = f"{OUT}/{name}.json"
    bars = {}
    if os.path.exists(path):
        for r in json.load(open(path)):
            bars[int(r[0])] = r
    pages = 0
    while pages < 8:
        before = min(bars) if bars else None
        url = f"https://api.geckoterminal.com/api/v2/networks/solana/pools/{pool}/ohlcv/minute?aggregate=15&limit=1000&currency=usd"
        if before:
            url += f"&before_timestamp={before}"
        d = get(url)
        if not d:
            print(name, "gave up", flush=True)
            break
        rows = d["data"]["attributes"]["ohlcv_list"]
        if not rows:
            break
        for r in rows:
            bars[int(r[0])] = r
        pages += 1
        arr = [[k] + bars[k][1:] for k in sorted(bars)]
        json.dump(arr, open(path, "w"))
        print(name, "page", pages, len(arr), time.strftime("%Y-%m-%d", time.gmtime(arr[0][0])), flush=True)
        time.sleep(7)
print("done", flush=True)
