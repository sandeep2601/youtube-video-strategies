"""Check every trade of a saved Fit Mom Trader run against the raw 1-minute bars, without the strategy's own code.

Usage: python -m scripts.krista_levels_check RUN_ID   (default settings, on a run without costs, where fills sit on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict

import numpy as np

from backtester.calendar_us import exchange_holidays, fed_days, news_days
from backtester.runs import RunStore


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    bars = {s: store.load_bars(run_id, s, "1m") for s in {t["symbol"] for t in report["trades"]}}
    slots = {s: (b.minute - 1080) % 1440 for s, b in bars.items()}
    found, wrong = Counter(), defaultdict(list)
    busy: dict[str, int] = {}

    def check(name: str, ok: bool, trade: int) -> None:
        found[name] += bool(ok)
        if not ok:
            wrong[name].append(trade)

    trades = report["trades"]
    for t in trades:
        b, slot, s = bars[t["symbol"]], slots[t["symbol"]], t["side"]
        i, out = int(np.searchsorted(b.ts, t["entry_ts"])), int(np.searchsorted(b.ts, t["exit_ts"]))
        day = int(b.day[i])
        z = int(np.searchsorted(b.day, day))
        o, h, low, c = (x[z:out + 1] * s for x in (b.open, b.high, b.low, b.close))
        if s < 0:
            h, low = low, h
        clock, volume, i = slot[z:out + 1], b.volume[z:out + 1], i - z
        asia = t["setup"].startswith("Asia")
        begin, ready, last = (0, 120, 300) if asia else (930, 990, 1260)
        found["trades"] += 1
        found[t["setup"].replace("_", " ")] += 1
        check("entered inside the session's hours", ready + 5 <= clock[i] < last + 3, t["id"])
        check("not a holiday or, in New York, a news day", day not in exchange_holidays() and (asia or day not in news_days() | fed_days()), t["id"])
        check("filled at the open", abs(t["entry_price"] * s - o[i]) < 1e-6, t["id"])
        hour = (clock >= begin) & (clock < ready)
        top, bottom = h[hour].max(), low[hour].min()
        middle, size = (top + bottom) / 2, top - bottom
        level = {"Failed_auction": bottom, "Asia_failed_break": bottom, "Continuation": middle, "Asia_retest": top}[t["setup"]]
        k = np.flatnonzero((clock[:i] // 5 == clock[i - 1] // 5))
        first, high, floor, close = o[k[0]], h[k].max(), low[k].min(), c[i - 1]
        check("a finished 5-minute candle", clock[i - 1] % 5 == 4, t["id"])
        check("the candle points with the trade and closes in its better half", close > first and high - close <= (high - floor) / 2 + 1e-9, t["id"])
        check("the candle closes back beyond the level", close > level, t["id"])
        # the test: the furthest price of the last 30 minutes at most, starting after price was on the good side
        since = np.flatnonzero((np.arange(i) >= i - 31) & (clock[:i] >= max(ready, clock[i - 1] - 30)))
        stops = np.minimum.accumulate(low[since][::-1])[::-1]
        j = np.flatnonzero(np.abs(stops - 0.01 - t["stop"] * s) < 1e-6)
        check("stop is one tick beyond the furthest price of the test", len(j) > 0, t["id"])
        check("the level was reached", low[since].min() <= level, t["id"])
        distance = close - t["stop"] * s
        target = {"Continuation": top, "Asia_retest": close + 3 * distance}.get(t["setup"], middle)
        check("target pays at least the risk", target - close >= distance - 1e-6, t["id"])
        if t["exit_reason"] == "target":
            found["targets"] += 1
            check("target is the level she names, and was reached", abs(t["exit_price"] * s - target) < 1e-6 and h[i:].max() >= target - 1e-6, t["id"])
        if t["setup"] == "Continuation":
            found["continuations"] += 1
            check("the first hour points with the trade", c[hour][-1] > max(o[hour][0], middle), t["id"])
            part = (clock >= begin) & (np.arange(len(clock)) < i)
            vwap = ((h + low + c)[part] / 3 * volume[part]).sum() / volume[part].sum()
            check("VWAP is within 15% of the range of the midpoint", abs(vwap - middle) <= 0.15 * size + 1e-9, t["id"])
        if t["setup"] == "Asia_retest":
            found["retests"] += 1
            earlier = (clock[:i - 5] >= ready) & (clock[:i - 5] % 5 == 4)
            check("a 5-minute candle had closed beyond the edge before", (c[:i - 5][earlier] > top).any(), t["id"])
        lost = [x for x in trades if x["entry_day"] == day and x["exit_ts"] < t["entry_ts"] and x["net"] < 0]
        opened = [x for x in trades if x["entry_ts"] < t["entry_ts"] <= x["exit_ts"] and x["entry_day"] == day]
        check("fewer than two losing or open trades that day", len(lost) + len(opened) < 2, t["id"])
        check("one position per market", busy.get(t["symbol"], 0) < t["entry_ts"], t["id"])
        busy[t["symbol"]] = t["exit_ts"]
        check("closed the same session", clock[i] + (t["exit_ts"] - t["entry_ts"]) // 60_000_000_000 <= (480 if asia else 1320) + 3, t["id"])
    for name, count in found.items():
        print(f"{count:6} {name}" + (f"   not matched: {len(wrong[name])} {wrong[name][:8]}" if wrong[name] else ""))


if __name__ == "__main__":
    main(sys.argv[1])
