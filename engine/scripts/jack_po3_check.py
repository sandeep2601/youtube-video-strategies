"""Check every trade of a saved JackTrades run against the raw 1-minute bars, without the strategy's own code.

Usage: python -m scripts.jack_po3_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np

from backtester.runs import RunStore


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    b = store.load_bars(run_id, "USTEC", "1m")
    ts, day, minute = b.ts, b.day, b.minute
    found = Counter()
    for t in report["trades"]:
        s, i = t["side"], int(np.searchsorted(ts, t["entry_ts"]))
        first = int(np.searchsorted(day, day[i]))
        ten = first + int(np.flatnonzero((minute[first:i + 1] >= 600) & (minute[first:i + 1] < 1020))[0])
        out = int(np.searchsorted(ts, t["exit_ts"]))
        o, h, low, c = (x[first:max(out, i) + 1] * s for x in (b.open, b.high, b.low, b.close))
        if s < 0:
            h, low = low, h
        clock = minute[first:]
        ten, i, out = ten - first, i - first, out - first
        found["trades"] += 1
        found["one trade a day, entered 10:01 to 11:29"] += 600 < clock[i] < 690
        found["direction agrees with today's candle at 10:00"] += o[ten] > o[0]
        found["filled at the open"] += abs(t["entry_price"] * s - o[i]) < 1e-6
        k = ten + int(np.argmin(low[ten:i]))
        found["stop is one tick beyond the 4-hour low"] += abs(low[k] - 0.01 - t["stop"] * s) < 1e-6
        # delivery: the signal candle closed beyond the open of the unbroken falling run that made the low
        j = k if c[k] < o[k] else k - 1
        begin = o[k]
        while j >= 0 and c[j] < o[j]:
            begin, j = o[j], j - 1
        found["closed back beyond the start of the falling run"] += c[i - 1] > begin
        holds = any(low[q] > h[q - 2] and c[q:i].min() >= h[q - 2] for q in range(k + 2, i))
        found["a new gap held until the entry"] += holds
        # liquidity: an earlier low of today (also the last 4-hour low), or an untouched 5-minute, 1-hour or 4-hour gap
        before = low[max(0, ten - 240):ten].min()
        swept = low[k] < before
        for q in range(15, k - 15):  # a swing that stood out for 15 minutes, first undercut after 10:00
            if low[q] == low[q - 15:q + 16].min():
                under = np.flatnonzero(low[q + 16:k + 1] < low[q])
                swept |= len(under) > 0 and q + 16 + under[0] >= ten
        a0 = max(0, first - 9000)
        slot_minutes = (b.minute[a0:first + k + 1] - 1080) % 1440
        hh, ll = (b.high, b.low) if s > 0 else (-b.low, -b.high)
        tapped = False
        for size in (5, 60, 240):
            key = day[a0:first + k + 1] * 1440 + slot_minutes // size
            st = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
            top, bottom = np.maximum.reduceat(hh[a0:first + k + 1], st), np.minimum.reduceat(ll[a0:first + k + 1], st)
            for q in range(2, len(st) - 1):
                if bottom[q] > top[q - 2] and bottom[q] >= low[k]:
                    touch = np.flatnonzero(ll[a0 + st[q + 1]:first + k + 1] <= bottom[q])
                    tapped |= len(touch) > 0 and a0 + st[q + 1] + touch[0] >= first + ten
        found["the wick took a low or touched a larger gap"] += swept or tapped
        if t["exit_reason"] == "target":
            found["targets"] += 1
            found["target is the high from 9:30 to the low, and was reached"] += (
                abs(h[max(0, ten - 30):k + 1].max() - t["exit_price"] * s) < 1e-6 and h[i:out + 1].max() >= t["exit_price"] * s - 1e-6)
        elif t["exit_reason"] == "session_end":
            found["closed at the end of the 4-hour candle"] += clock[out] >= 840 or out == len(o) - 1
    for name, count in found.items():
        print(f"{count:6} {name}")


if __name__ == "__main__":
    main(sys.argv[1])
