"""Rebuild every trade of a saved Raschke breakout run from the raw 15-minute bars, without the strategy's own code, and compare three exits.

Usage: python -m scripts.raschke_breakout_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np
import pandas as pd

from backtester.runs import RunStore

HOURS = {"GER40": ("Europe/Berlin", "09:00", "17:30"), "XAUUSD": ("America/New_York", "08:30", "13:30"), "USOIL": ("America/New_York", "09:00", "14:30")}
SHARE, WINDOW, ATR_DAYS = 0.40, 150, 10


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    found, wrong = Counter(), []
    best, results = Counter(), {"small": [], "large": [], "trail": []}
    for s in report["config"]["markets"]:
        b = store.load_bars(run_id, s, "15m")
        zone, opens, closes = HOURS.get(s, ("America/New_York", "09:30", "16:00"))
        f = pd.DataFrame({"o": b.open, "h": b.high, "l": b.low, "c": b.close, "day": b.day}, index=pd.to_datetime(b.ts, utc=True).tz_convert(zone))
        f["n"] = np.arange(len(f))
        daily = f.groupby("day").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
        before = daily.c.shift(1).fillna(daily.c)
        true = pd.concat([daily.h, before], axis=1).max(axis=1) - pd.concat([daily.l, before], axis=1).min(axis=1)
        seeded = true.copy()  # Wilder's average: a plain mean first, then 1/10 of each new day
        seeded.iloc[ATR_DAYS - 1] = true.iloc[:ATR_DAYS].mean()
        unit = seeded.iloc[ATR_DAYS - 1:].ewm(alpha=1 / ATR_DAYS, adjust=False).mean().reindex(daily.index).shift(1)
        trades = {t["entry_day"]: t for t in report["trades"] if t["symbol"] == s}
        found["trades"] += len(trades)
        begin = pd.Timestamp(report["config"]["start"]).value // 86_400_000_000_000
        busy, seen = -1, set()  # bar at which the last trade ended
        session = f.between_time(opens, closes, inclusive="left")
        groups = [(d, g) for d, g in session.groupby("day") if d >= begin]
        for k, (day, g) in enumerate(groups):
            if g.index[0].strftime("%H:%M") != opens or g.n.iloc[0] < busy:
                continue
            a, move = g.n.iloc[0], SHARE * unit[day]
            up, down = b.open[a] + move, b.open[a] - move
            live = g[g.index < g.index[0] + pd.Timedelta(minutes=WINDOW)]
            last = f.n[f.day == day].iloc[-1]
            hit = live[((live.h >= up - 1e-9) | (live.l <= down + 1e-9)) & (live.n < last)]
            t = trades.get(day)
            if (t is None) != hit.empty:
                wrong.append((s, day, "missed" if t is None else "no reason to trade"))
                continue
            if t is None:
                found["sessions without a breakout, and without a trade"] += 1
                continue
            seen.add(day)
            i, side = hit.n.iloc[0], t["side"]
            level = up if side > 0 else down
            fill = max(level, b.open[i]) if side > 0 else min(level, b.open[i])
            both = b.high[i] >= up and b.low[i] <= down
            good = (both or (b.high[i] >= up) == (side > 0)) and abs(t["entry_price"] - fill) < 1e-6 and abs(t["stop"] - (fill - side * move)) < 1e-6 and \
                b.ts[i] <= t["entry_ts"] < b.ts[i] + b.tf_ns
            found["entry, side and stop rebuilt"] += good
            if not good:
                wrong.append((s, t["id"], "entry"))
            # the exit: the stop, or the close of this session for a loser, or the close of the next session for a winner
            out = None
            ends = []
            for _, g2 in groups[k:k + 2]:
                z = g2.n.iloc[-1] + 1
                short = z >= len(b.day) or b.day[z] != b.day[z - 1]
                ends.append((z - 1, b.close[z - 1]) if short else (z, b.open[z]))
                test = b.open[z - 1] if short else b.open[z]
                if len(ends) == 1 and side * (test - fill) <= 0:
                    break
            x, price = ends[-1]
            stop = t["stop"]
            entry_bar_stop = t["exit_ts"] < b.ts[i] + b.tf_ns
            hits = [j for j in range(i + (not entry_bar_stop), x + (b.day[min(x + 1, len(b.day) - 1)] != b.day[x])) if (b.low[j] <= stop if side > 0 else b.high[j] >= stop)]
            if hits:
                j = hits[0]
                out = ("stop", stop if j == i else min(stop, b.open[j]) if side > 0 else max(stop, b.open[j]))
                busy = j + 1
            else:
                out = ("session_end" if len(ends) == 1 else "time_exit", price)
                busy = x
            if t["exit_reason"] == "end_of_test":
                found["still open at the end"] += 1
                continue
            good = t["exit_reason"] == out[0] and abs(t["exit_price"] - out[1]) < 1e-6
            found["exit rebuilt: " + out[0]] += good
            if not good:
                wrong.append((s, t["id"], "exit", out, t["exit_reason"], t["exit_price"]))
            # the same entry with a small target, a large target and a trail, each for at most five sessions
            far = groups[min(k + 4, len(groups) - 1)][1].n.iloc[-1]
            for name, r in exits(b, i, far, side, fill, unit[day], move).items():
                results[name].append(r)
            r = {n: v[-1] for n, v in results.items()}
            top = max(r.values())
            winners = [n for n, v in r.items() if v > top - 1e-9]
            best["all three alike" if len(winners) == 3 else " and ".join(winners)] += 1
        for day in set(trades) - seen:
            wrong.append((s, trades[day]["id"], "traded while busy or outside a session"))
    for name, n in found.items():
        print(f"{n:6} {name}")
    print("not matched:", len(wrong), wrong[:12])
    total = sum(best.values())
    print("best of three exits for each entry, without costs:", ", ".join(f"{k} {v / total:.0%}" for k, v in best.most_common()))
    for k, v in results.items():
        print(f"   {k:6} average {np.mean(v):+.3f} +- {1.96 * np.std(v) / len(v) ** .5:.3f} average ranges")


def exits(b, i: int, far: int, side: int, fill: float, unit: float, move: float) -> dict[str, float]:
    """Result in average ranges. When a bar holds both the stop and the target, the stop counts."""
    high, low = (b.high, b.low) if side > 0 else (-b.low, -b.high)
    o, c, entry = b.open * side, b.close * side, fill * side
    out = {}
    for name, target in (("small", 0.5), ("large", 3.0), ("trail", None)):
        stop, peak, price = entry - move, entry, c[far]
        for j in range(i + 1, far + 1):
            if low[j] <= stop:
                price = min(stop, o[j])
                break
            if target and high[j] >= entry + target * unit:
                price = entry + target * unit
                break
            peak = max(peak, high[j])
            if target is None:
                stop = max(stop, peak - 2.5 * unit)
        out[name] = (price - entry) / unit
    return out


if __name__ == "__main__":
    main(sys.argv[1])
