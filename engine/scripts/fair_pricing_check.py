"""Rebuild the Fair Pricing trades from a saved run with separate, simpler code and compare them with the engine's.

Usage: python -m scripts.fair_pricing_check RUN_ID   (evaluation bracket, both signals, morning, and an
account that never runs out of margin)
"""

from __future__ import annotations

import sys

import numpy as np

from backtester.calendar_us import exchange_holidays, news_days
from backtester.runs import RunStore


def rebuild(o, h, low, c, day, minute, spread, slip, p):
    n = len(o)
    body = np.abs(c - o)
    green, red = c > o, c < o
    trades = []
    for d in np.unique(day):
        at = np.flatnonzero((day == d) & (minute == 570))
        if not len(at) or d in exchange_holidays():
            continue
        a = at[0]
        early = np.flatnonzero((day[:a] == d) & ((minute[:a] < 510) | (minute[:a] >= 1020)))
        before = c[early[-1]] if len(early) else None
        fair, wait_news = o[a], p["news"] and d in news_days() and before is not None
        k = 2 if p["double_wide"] and h[a] - low[a] > p["stop_points"] else 1
        stop, target = p["stop_points"] * k, p["target_points"] * k
        losses, busy_until = 0, -1
        for i in range(a, min(n, a + 400)):
            if day[i] != d or minute[i] >= 570 + p["minutes"]:
                break
            if wait_news and low[i] <= before <= h[i]:
                fair, wait_news = before, False
            if i < busy_until or losses >= p["max_losses"]:
                continue
            up = down = False
            # structure: the latest three-bar swing whose level no close has crossed since it formed
            for j in range(i - 2, i - 3000, -1):
                if h[j] > h[j - 1] and h[j] > h[j + 1]:
                    up = c[i] > h[j] and not (c[j + 2:i] > h[j]).any()
                    break
            for j in range(i - 2, i - 3000, -1):
                if low[j] < low[j - 1] and low[j] < low[j + 1]:
                    down = c[i] < low[j] and not (c[j + 2:i] < low[j]).any()
                    break
            if i == a:
                side = 1 if green[i] and up else -1 if red[i] and down else 0
                if not (side and p["continuation"]):
                    continue
            else:
                side = 1 if fair > c[i] else -1
                bigger = body[i] > body[i - 1] > 0
                push = bigger and (green[i] and red[i - 1] and c[i] > h[i - 1] if side > 0
                                   else red[i] and green[i - 1] and c[i] < low[i - 1])
                if not (push or (up if side > 0 else down)) or abs(fair - c[i]) < target * p["room_pct"] / 100:
                    continue
            e = i + 1
            price = o[e] + (spread[e] + slip[e] if side > 0 else -slip[e])
            for x in range(e, n):
                if x > e and minute[x] >= 960:
                    out, why = o[x] - slip[x] if side > 0 else o[x] + spread[x] + slip[x], "session_end"
                    break
                ask = spread[x] if side < 0 else 0
                worst, best = (low[x], h[x]) if side > 0 else (h[x] + ask, low[x] + ask)
                if side * (worst - price) <= -stop:
                    first = o[x] + ask
                    level = first if side * (first - price) < -stop else price - side * stop
                    out, why = level - side * slip[x], "stop"
                    break
                if side * (best - price) >= target:
                    out, why = price + side * target, "target"
                    break
            losses = losses + 1 if side * (out - price) < 0 else 0
            busy_until = x
            trades.append((e, side, price, x, out, why))
    return trades


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    cfg, inst = report["config"], report["instruments"]["USTEC"]
    b = store.load_bars(run_id, "USTEC", "1m")
    slip = inst["slippage"] * b.open / inst["ref_price"]
    spread = np.where(b.spread > 0, b.spread, inst["spread"] * b.open / inst["ref_price"])
    mine = [t for t in rebuild(b.open, b.high, b.low, b.close, b.day, b.minute, spread, slip, cfg["params"])
            if b.ts[t[0]] >= np.datetime64(cfg["start"]).astype("datetime64[ns]").astype(np.int64)]
    theirs = [(int(np.searchsorted(b.ts, t["entry_ts"])), t["side"], t["entry_price"], int(np.searchsorted(b.ts, t["exit_ts"])),
               t["exit_price"], t["exit_reason"]) for t in report["trades"]]
    same = sum(x[:2] == y[:2] and x[3] == y[3] and x[5] == y[5] and abs(x[2] - y[2]) < 1e-6 and abs(x[4] - y[4]) < 1e-6
               for x, y in zip(mine, theirs))
    print(f"rebuilt {len(mine)} trades, engine {len(theirs)}, identical {same}")
    for x, y in zip(mine, theirs):
        if x[:2] != y[:2] or x[3] != y[3] or abs(x[4] - y[4]) > 1e-6:
            print("first difference\n  rebuilt", x, "\n  engine ", y)
            break


if __name__ == "__main__":
    main(sys.argv[1])
