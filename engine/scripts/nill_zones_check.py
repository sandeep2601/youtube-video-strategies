"""Check every trade of a saved Patrick Nill run against the raw 15-minute bars, without the strategy's own code.

The zone is worked back from the trade's own stop and target, then looked for in the bars before the entry.
Usage: python -m scripts.nill_zones_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict

import numpy as np

from backtester.runs import RunStore
from scripts.tori_lines_check import average_range

MOVE, MOVE_BARS, WIDEST, AGE, STOP, REWARD = 1.0, 96, 0.5, 32, 0.20, 3


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    found, wrong = Counter(), defaultdict(list)
    data = {}
    for s in {t["symbol"] for t in report["trades"]}:
        b = store.load_bars(run_id, s, "15m")
        starts = np.flatnonzero(np.r_[True, b.day[1:] != b.day[:-1]])
        ends = np.r_[starts[1:], len(b.day)]
        daily = [np.array([f(x[a:z]) for a, z in zip(starts, ends, strict=True)]) for f, x in
                 ((np.max, b.high), (np.min, b.low), (lambda v: v[-1], b.close))]
        data[s] = b, b.day[starts], average_range(*daily), daily[2]

    def check(name: str, ok: bool, trade: int) -> None:
        found[name] += bool(ok)
        if not ok:
            wrong[name].append(trade)

    for t in report["trades"]:
        b, days, atr, closes = data[t["symbol"]]
        n, side, kind = t["id"], t["side"], t["setup"]
        i, out = (int(np.searchsorted(b.ts, t[k], "right")) - 1 for k in ("entry_ts", "exit_ts"))
        found["trades"] += 1
        found[kind.replace("_", " ")] += 1
        minute = int(b.minute[i])
        check("entered from 8:00 a.m. to 5:00 p.m. Frankfurt, away from 2:00 p.m.", 120 <= minute < 660 and not 450 <= minute < 540, n)
        d = int(np.searchsorted(days, b.day[i]))
        check("no two-week move above 20%", abs(closes[d - 1] / closes[d - 11] - 1) <= 0.2, n)
        matches = []
        for rally in (1, -1):  # the large move before the zone, in the view where it went up
            h, low, c = (b.high, b.low, b.close) if rally > 0 else (-b.low, -b.high, -b.close)
            s, entry, stop = side * rally, t["entry_price"] * rally, t["stop"] * rally
            for x in range(max(MOVE_BARS, i - 2500), i - AGE):
                if h[x] < h[x - MOVE_BARS:x + 4].max():
                    continue
                origin, unit = low[x - MOVE_BARS:x + 1].min(), atr[int(np.searchsorted(days, b.day[min(x + 3, len(b.day) - 1)])) - 1]
                if h[x] - origin < MOVE * unit - 1e-9:
                    continue
                tops = np.unique(np.r_[h[x], np.maximum.accumulate(h[x:x + 400])[:i - x]])
                floor = np.unique(np.minimum.accumulate(low[x + 1:min(i, x + 400)]))
                # the zone's height follows from the entry and the first stop
                for top in tops[tops <= h[x] + 0.5 * (h[x] - origin)]:  # wicks may have raised it while the zone formed
                    size = None
                    if kind == "Range":
                        size = abs(entry - stop) / STOP
                        edge = top if s < 0 else top - size
                        good = abs(entry - edge) < 2e-2
                        size = size if good else None
                    elif kind == "Breakout" and s > 0 and abs(entry - top) < 2e-2:
                        size = (entry - stop) / 1.05
                    elif kind == "Breakout" and s < 0:
                        size = (stop - entry) / 1.05
                        size = size if abs(entry + size - top) < 2e-2 else None
                    elif kind == "Failed_break":
                        # the stop is beyond the sweep by 5% of the height: try every floor the zone could have
                        for f in floor:
                            reach = (stop + 0.05 * (top - f)) if s > 0 else (stop - 0.05 * (top - f))
                            near = low[max(x, i - 200):i] if s > 0 else h[max(x, i - 200):i]
                            inside = f < c[i - 1] < top and np.abs(near - reach).min() < 2e-2
                            if inside and (reach < f if s > 0 else reach > top):
                                size = top - f
                                matches.append((rally, x, top, size, origin, s))
                        size = None
                    if size and np.abs(floor - (top - size)).min(initial=9e9) < 2e-2:
                        matches.append((rally, x, top, size, origin, s))
        matches = [m for m in matches if m[3] <= WIDEST * (m[2] - m[4]) + 1e-6]
        check("a zone after a large move, at most half its height, explains entry and stop", bool(matches), n)
        if not matches:
            continue
        aims, touched = [], False
        for rally, x, top, size, origin, s in matches:
            h, low = (b.high, b.low) if rally > 0 else (-b.low, -b.high)
            # measured on the zone as it stood on each bar: a later wick may have widened it after the return
            high_so_far, low_so_far = np.maximum.accumulate(h[x:i])[1:], np.minimum.accumulate(low[x + 1:i])
            back = h[x + 1:i] >= high_so_far - 0.1 * (high_so_far - low_so_far) - 1e-9
            turned = np.r_[False, (low[x + 2:i] > low_so_far[:-1])]  # this bar held above the pullback's low
            touched |= bool((back & turned).any())
            aims.append((((top if s > 0 else top - size) if kind == "Range" else top + top - origin if s > 0 else origin) * rally))
        check("price returned to the first edge after the pullback", touched, n)
        ahead = [abs(a - t["entry_price"]) / abs(t["entry_price"] - t["stop"]) for a in aims]
        check("the target pays at least three times the risk", max(ahead) >= REWARD - 0.35, n)  # a failed break fills at the next open
        if t["exit_reason"] == "target":
            found["targets"] += 1
            check("closed at the zone's target", min(abs(a - t["exit_price"]) for a in aims) < 2e-2, n)
        elif t["exit_reason"] == "stop":
            found["first stops"] += 1
            beyond = b.open[out] if side * (b.open[out] - t["stop"]) < 0 else t["stop"]
            check("the stop filled at its level, or at the open beyond it", abs(t["exit_price"] - beyond) < 2e-2, n)
        elif t["exit_reason"] == "trail":
            found["moved stops"] += 1
            check("a moved stop is better than the first one and not used on range trades", side * (t["exit_price"] - t["stop"]) > 0 and kind != "Range", n)
    for s in data:
        mine = sorted((t for t in report["trades"] if t["symbol"] == s), key=lambda t: t["entry_ts"])
        check(f"one position at a time in {s}", all(a["exit_ts"] <= z["entry_ts"] for a, z in zip(mine, mine[1:], strict=False)), 0)
    for name, count in found.items():
        print(f"{count:6} {name}" + (f"   not matched: {len(wrong[name])} {wrong[name][:10]}" if wrong[name] else ""))
    for name in wrong:
        if name not in found:
            print("     0", name, wrong[name][:10])


if __name__ == "__main__":
    main(sys.argv[1])
