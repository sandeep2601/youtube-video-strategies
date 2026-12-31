"""Check every trade of a saved Candace Lau run against the raw 1-minute bars, without the strategy's own code.

Usage: python -m scripts.lau_scalp_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from backtester.runs import RunStore

BACK = 15_000  # bars searched for untouched levels, about 11 trading days


def swings(low: np.ndarray, close: np.ndarray, n: int) -> np.ndarray:
    """Positions of bars that are the lowest of the n bars on each side, with price above them when that becomes known."""
    lowest = sliding_window_view(low, 2 * n + 1).min(axis=1)
    q = np.flatnonzero(low[n:len(low) - n] == lowest) + n
    return q[close[q + n] > low[q]]


def untouched(low: np.ndarray, at: np.ndarray, value: np.ndarray, known: int, j: int) -> np.ndarray:
    """Levels known by bar j - 1 and not traded below before bar j. A level made at bar q is known `known` bars later."""
    keep = at + known < j
    at, value = at[keep], value[keep]
    lowest_since = np.minimum.accumulate(low[:j][::-1])[::-1]  # lowest low from each bar up to j - 1
    return value[lowest_since[at + 1] >= value]


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    b = store.load_bars(run_id, "USTEC", "1m")
    slot = (b.minute - 1080) % 1440
    days, starts = np.unique(b.day, return_index=True)
    ends = np.r_[starts[1:], len(b.day)]
    found, wrong = Counter(), defaultdict(list)
    result: dict[int, float] = defaultdict(float)
    begin_equity: dict[int, float] = {}

    def check(name: str, ok: bool, trade: int) -> None:
        found[name] += bool(ok)
        if not ok:
            wrong[name].append(trade)

    for t in report["trades"]:
        s, i, out = t["side"], int(np.searchsorted(b.ts, t["entry_ts"])), int(np.searchsorted(b.ts, t["exit_ts"]))
        z = max(0, i - BACK)
        o, h, low, c = (x[z:out + 1] * s for x in (b.open, b.high, b.low, b.close))
        if s < 0:
            h, low = low, h
        k0, x0 = int(np.searchsorted(days, b.day[i])), out - z
        first, i = starts[k0] - z, i - z
        found["trades"] += 1
        m = slot[z + i]
        london = 480 <= m < 660
        check("entered 2:00 to 4:59 or 9:00 to 10:29 a.m.", london or 900 <= m < 990, t["id"])
        check("filled at the open", abs(t["entry_price"] * s - o[i]) < 1e-6, t["id"])
        body = c[i - 1] - o[i - 1]
        check("signal candle is 1.5 times the average body", body > 0 and body >= 1.5 * np.abs(c[i - 21:i - 1] - o[i - 21:i - 1]).mean() - 1e-9, t["id"])
        k = i - 16 + int(np.argmin(low[i - 16:i]))
        check("stop is one tick beyond the low of the last 15 minutes", abs(low[k] - 0.01 - t["stop"] * s) < 1e-6, t["id"])
        distance = c[i - 1] - low[k] + 0.01
        check("stop is within the limit for the session", distance <= (25 if london else 40) * abs(c[i - 1]) / 30_000 + 1e-9, t["id"])
        check("in the cheap half of the day's range", c[i - 1] < (h[first:i].max() + low[first:i].min()) / 2, t["id"])
        # the first close beyond a gap that the drop left behind
        inverted = any(low[q - 2] > h[q] and c[i - 1] > low[q - 2] and c[q:i - 1].max() <= low[q - 2] for q in range(k - 15, i - 1))
        check("first close beyond a falling gap", inverted, t["id"])

        # levels: swings plus the lows and highs of the previous day, Asia and London
        def keys(x: np.ndarray, j: int) -> list[float]:
            since = [(starts[k0 - n] - z, x[starts[k0 - n - 1] - z:ends[k0 - n - 1] - z].min()) for n in range(5) if k0 - n - 1 >= 0 and starts[k0 - n - 1] >= z]
            for n in range(6):
                if starts[k0 - n] < z:
                    continue
                a, e = starts[k0 - n] - z, min(ends[k0 - n] - z, len(x))
                clock = slot[a + z:e + z]
                for u, v in ((0, 360), (480, 660)):
                    inside = np.flatnonzero((clock >= u) & (clock < v))
                    if len(inside) and a + inside[-1] + 1 < j:
                        since.append((a + inside[-1] + 1, x[a + inside].min()))
            return [v for at, v in since if at < j and x[at:j].min(initial=np.inf) >= v]

        q15 = swings(low[:i], c[:i], 15)
        swept = False
        for j in range(k, k - 90, -1):
            pool = np.r_[untouched(low, q15, low[q15], 15, j), keys(low, j)]
            swept = bool((pool > low[j]).any())
            if swept or low[j:k + 1].min() < low[k]:
                break
        check("the drop took an untouched low", swept, t["id"])
        if t["exit_reason"] == "target":
            found["targets"] += 1
            up = -h
            q3 = swings(up[:i], -c[:i], 3)
            pool = -np.r_[untouched(up, q3, up[q3], 2, i), keys(up, i)]
            pays = pool[(pool >= c[i - 1] + 2 * distance - 1e-9) & (pool > c[i - 1])]
            check("target is the nearest untouched high that pays 1:2, and was reached",
                  len(pays) > 0 and abs(pays.min() - t["exit_price"] * s) < 1e-6 and h[i:x0 + 1].max() >= t["exit_price"] * s - 1e-6, t["id"])
        day = int(b.day[z + i])
        base = begin_equity.setdefault(day, t["equity_at_entry"])
        change = result[day] / base * 100
        check("the day was not yet at -2% or +3%", -2 < change < 3, t["id"])
        result[day] += t["net"]
        check("held 60 minutes at most", t["exit_ts"] - t["entry_ts"] <= 3600 * 10**9 or out - (z + i) <= 60, t["id"])
    for name, count in found.items():
        print(f"{count:6} {name}" + (f"   not matched: {wrong[name][:8]}" if wrong[name] else ""))


if __name__ == "__main__":
    main(sys.argv[1])
