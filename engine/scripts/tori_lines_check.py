"""Check every trade of a saved Tori Trades run against the raw 15-minute bars, without the strategy's own code.

Instead of building her chain of lines, this tries every pair of swing lows and keeps the lines that no price crosses.
Usage: python -m scripts.tori_lines_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict

import numpy as np

from backtester.runs import RunStore

HISTORY, SHORTEST, NEAR, AWAY, BUFFER, SWING = 60, 24, 0.10, 0.40, 0.02, 5


def average_range(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    """Wilder's 20-day average true range after each day."""
    out, value = np.full(len(high), np.nan), 0.0
    for i in range(len(high)):
        before = close[i - 1] if i else close[0]
        true = max(high[i], before) - min(low[i], before) if i else high[0] - low[0]
        value = value + true / 20 if i < 20 else (value * 19 + true) / 20
        out[i] = value if i >= 19 else np.nan
    return out


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    found, wrong = Counter(), defaultdict(list)
    free_at = 0

    def check(name: str, ok: bool, trade: int) -> None:
        found[name] += bool(ok)
        if not ok:
            wrong[name].append(trade)

    b = store.load_bars(run_id, "USOIL", "15m")
    starts = np.flatnonzero(np.r_[True, b.day[1:] != b.day[:-1]])
    ends = np.r_[starts[1:], len(b.day)]
    atr = average_range(*(np.array([f(x[s:e]) for s, e in zip(starts, ends, strict=True)]) for f, x in
                          ((np.max, b.high), (np.min, b.low), (lambda v: v[-1], b.close))))
    for t in report["trades"]:
        s, n = t["side"], t["id"]
        i, out = (int(np.searchsorted(b.ts, t[k], "right")) - 1 for k in ("entry_ts", "exit_ts"))
        o, h, low, c = (x * s for x in (b.open, b.high, b.low, b.close))
        if s < 0:
            h, low = low, h
        j = i - 1  # the bounce candle
        day = int(np.searchsorted(b.day[starts], b.day[j]))
        unit, first = atr[day - 1], starts[max(0, day - HISTORY)]
        found["trades"] += 1
        check("filled at the next open", abs(t["entry_price"] * s - o[i]) < 1e-6, n)
        check("the bounce candle points with the trade", c[j] > o[j], n)
        # her lines: start at the lowest low or a later corner, touch two lows, and have no low under them
        seen = low[first:j - SWING + 1]
        a = len(seen) - 1 - int(np.argmin(seen[::-1]))
        lines = []
        while a < len(seen) - 1:
            slopes = (seen[a + 1:] - seen[a]) / np.arange(1, len(seen) - a)
            z = a + 1 + int(np.flatnonzero(slopes <= slopes.min() + 1e-12)[-1])
            lines.append((first + a, first + z, float(slopes.min())))
            a = z
        good = []
        for a, z, slope in lines:
            x = np.arange(z + 1, j + 1)
            value = low[a] + slope * (x - a)
            if z - a < SHORTEST or not len(x) or (c[x] < value - 1e-9).any() or low[j] > value[-1] + NEAR * unit + 1e-9:
                continue
            if (h[x[:-1]] >= value[:-1] + AWAY * unit - 1e-9).any() and abs(min(value[-1], low[j]) - BUFFER * unit - t["stop"] * s) < 2e-3:
                good.append((a, slope))
        check("a line she could draw explains the entry and the stop", bool(good), n)
        if not good:
            continue
        a, slope = good[-1]
        line = low[a] + slope * (np.arange(len(c)) - a)
        through = np.flatnonzero(c[i:] < line[i:])
        broke = i + int(through[0]) if len(through) else len(c)
        check("no candle closed through the line while the trade was open", out <= broke + 1, n)
        if t["exit_reason"] == "line_break":
            found["line breaks"] += 1
            check("closed at the open after the first close through the line", out == broke + 1 and abs(t["exit_price"] * s - o[out]) < 1e-6, n)
        elif t["exit_reason"] in ("stop", "trail"):
            found["stops"] += 1
            level = t["stop"] * s
            for k in range(i + SWING, out):  # every swing low near the line lifts the stop
                p = k - SWING
                if p >= i and low[p] <= low[p - SWING:k + 1].min() and low[p] <= line[p] + NEAR * unit:
                    level = max(level, min(low[p], line[k]) - BUFFER * unit)
            check("the stop filled at its level, or at the open beyond it", abs(t["exit_price"] * s - min(level, o[out])) < 2e-3, n)
            check("price reached the stop", low[out] <= level + 2e-3, n)
        check("one position at a time", t["entry_ts"] >= free_at, n)
        free_at = t["exit_ts"]
    for name, count in found.items():
        print(f"{count:6} {name}" + (f"   not matched: {len(wrong[name])} {wrong[name][:8]}" if wrong[name] else ""))


if __name__ == "__main__":
    main(sys.argv[1])
