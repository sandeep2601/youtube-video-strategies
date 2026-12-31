"""Check every trade of a saved Percoco run against the raw 1-minute bars, without using the strategy's own code.

Usage: python -m scripts.percoco_check RUN_ID   (best on a run without costs, where fills sit exactly on the levels)
"""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np

from backtester.runs import RunStore


def main(run_id: str) -> None:
    store = RunStore()
    report = store.load(run_id)
    p = report["config"]["params"]
    n15, n1, block = p.get("swing_slow", 5), p.get("swing_fast", 5), p.get("stop_at", "sweep") == "block"
    b = store.load_bars(run_id, "BTCUSD", "1m")
    ts, o, h, low, c = b.ts, b.open, b.high, b.low, b.close
    slot = ts // (15 * 60 * 10**9)
    first = np.flatnonzero(np.r_[True, slot[1:] != slot[:-1]])
    last = np.r_[first[1:], len(ts)] - 1
    H, L = np.maximum.reduceat(h, first), np.minimum.reduceat(low, first)
    found = Counter()
    for t in report["trades"]:
        s, i = t["side"], int(np.searchsorted(ts, t["entry_ts"]))
        level = t["entry_price"]
        hi, lo_ = (h, low) if s > 0 else (-low, -h)  # look at shorts upside down
        found["trades"] += 1
        # 1-minute gap whose middle is the entry, formed before the fill
        hit = [k for k in range(max(2, i - 125), i) if hi[k - 2] < lo_[k] and abs((hi[k - 2] + lo_[k]) / 2 - level * s) < 0.006]
        found["entry is the middle of a 1-minute gap"] += bool(hit)
        if not hit:
            continue
        k = hit[-1]
        # the deepest price of the window before the entry
        w = np.arange(max(0, i - 125), i)
        deep = [j for j in w if j <= k and abs(lo_[j] - (t["stop"] * s + 0.01)) < 0.006]
        if not block:
            found["stop is one tick beyond a 1-minute low or high"] += bool(deep)
            if deep:
                j = deep[-1]
                found["nothing went beyond it before the entry"] += lo_[j:i].min() >= lo_[j] - 1e-9
                top = hi[j:i].max()
                back = (top - level * s) / (top - lo_[j]) * 100
                found["entry at least half way back"] += back >= 50 - 0.01
        # 15-minute gap touched in the two hours before, still untouched until then
        q = int(np.searchsorted(first, i, side="right")) - 1
        X, Y = (H, L) if s > 0 else (-L, -H)
        ok = False
        for g in range(max(2, q - 100), q):
            if X[g - 2] < Y[g]:
                a, e = last[g] + 1, i + 1
                touched = np.flatnonzero(lo_[a:e] <= Y[g])
                if len(touched) and i - (a + touched[0]) <= 121:
                    ok = True
                    break
        found["a fresh 15-minute gap was touched within two hours"] += ok
        x = int(np.searchsorted(ts, t["exit_ts"]))
        risk = (level - t["stop"]) * s
        if t["exit_reason"] == "target":
            found["targets"] += 1
            found["target reached at 4 times the risk"] += hi[i:x + 1].max() >= level * s + p.get("reward_risk", 4) * risk - 0.02
        elif t["exit_reason"] == "breakeven":
            found["breakevens"] += 1
            found["a close beyond the earlier extreme came first"] += (c[i:x] * s).max() > level * s
    for name, count in found.items():
        print(f"{count:6} {name}")


if __name__ == "__main__":
    main(sys.argv[1])
