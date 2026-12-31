"""Check every trade of a saved Percoco New York open run against the raw 1-minute bars, without the strategy's own code.

Usage: python -m scripts.percoco_open_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np

from backtester.runs import RunStore


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    cfg = report["config"]
    p, market = cfg["params"], cfg["markets"][0]
    n, window, times = p.get("swing", 3), p.get("minutes", 90), p.get("reward_risk", 4)
    b = store.load_bars(run_id, market, "1m")
    ts, day, minute = b.ts, b.day, b.minute
    body = np.abs(b.close - b.open)
    found = Counter()
    for t in report["trades"]:
        s, i = t["side"], int(np.searchsorted(ts, t["entry_ts"]))
        a, e = int(np.searchsorted(day, day[i])), i + 1  # this trading day up to the entry
        y = int(np.searchsorted(day, day[a - 1])) if a else 0
        o, h, low, c = (x[y:max(e, int(np.searchsorted(ts, t["exit_ts"])) + 1)] * s for x in (b.open, b.high, b.low, b.close))
        if s < 0:
            h, low = low, h
        a, i, off = a - y, i - y, y  # positions inside the cut
        entry, stop = t["entry_price"] * s, t["stop"] * s
        first = next(j for j in range(a, i + 1) if minute[off + j] == 570 or 570 < minute[off + j] < 1020)
        found["trades"] += 1
        found["entered inside the window"] += 570 < minute[off + i] < 570 + window
        gaps = [k for k in range(first + 2, i) if low[k] > h[k - 2] and abs((low[k] + h[k - 2]) / 2 - entry) < 1e-6]
        found["entry is the middle of a gap made after 9:30"] += bool(gaps)
        if not gaps:
            continue
        k = gaps[-1]
        average = body[off + k - 21:off + k - 1].mean()
        found["the gap candle was at least 1.5 times the average"] += body[off + k - 1] >= p.get("impact", 1.5) * average - 1e-9
        found["stop is one tick beyond a candle since 9:30"] += bool((np.abs(low[first:k] - 0.01 - stop) < 1e-6).any())
        # the sweep: the lowest price since 9:30 that was not undercut again before the entry
        deep = first + int(np.argmin(low[first:k]))
        options = [deep] + [j for j in range(first, k) if low[j] <= low[j:i].min() + 1e-12]
        swept = shifted = False
        for j in options:
            levels = [low[q] for q in range(a + n, j - n + 1) if low[q] <= low[q - n:q + n + 1].min() and low[q] < c[q + n]]
            night = low[a:first]
            levels += [low[:a].min()] + ([night.min()] if len(night) else [])
            swept |= any(low[j] < x for x in levels)
            highs = [h[q] for q in range(max(n, j - 400), i - n) if h[q] >= h[q - n:q + n + 1].max()]
            shifted |= any(c[j:i].max() > x for x in highs)
        found["a low was swept after 9:30"] += swept
        found["a candle closed through a swing before the entry"] += shifted
        x = int(np.searchsorted(ts, t["exit_ts"])) - off
        if t["exit_reason"] == "target":
            found["targets"] += 1
            found["target reached at the planned multiple"] += h[i:x + 1].max() >= entry + times * (entry - stop) - 1e-6
        elif t["exit_reason"] == "breakeven":
            found["breakevens"] += 1
            found["a close beyond the earlier high came first"] += c[i:x].max() > h[k:i].max() - 1e-9
    for name, count in found.items():
        print(f"{count:6} {name}")


if __name__ == "__main__":
    main(sys.argv[1])
