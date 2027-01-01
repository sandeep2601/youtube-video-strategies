"""Test Linda Raschke's claim (video caLSbXnkaj4, 17:53): about 80% of intraday volume spikes sit on an earlier small intraday swing high or low.

Volume is the number of price changes MT5 recorded in each bar, because these markets have no exchange volume. A spike is a 5-minute bar with at
least three times the usual volume for that time of day (median of the last 20 days) and twice the average of the last hour. A swing needs three
lower highs, or higher lows, on both sides, on the same trading day. Large bars cross more prices, so ordinary bars of the same size are the yardstick.
Usage: python -m scripts.raschke_spikes [START] [END]
"""

from __future__ import annotations

import sys

import numpy as np

from backtester.bars import Bars, Days, iso_to_day
from backtester.data import BarStore

MARKETS = ("US500", "USTEC", "GER40", "XAUUSD", "USOIL")
TIMES, LOCAL, DAYS, SIDE = 3, 2, 20, 3


def five(b: Bars) -> Bars:
    key = b.ts // (5 * 60_000_000_000)
    a = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    z = np.r_[a[1:], len(key)] - 1
    return Bars(b.symbol, "5m", key[a] * 5 * 60_000_000_000, b.open[a], np.maximum.reduceat(b.high, a), np.minimum.reduceat(b.low, a), b.close[z],
                np.add.reduceat(b.volume, a), b.spread[a], b.day[a], b.minute[a] // 5 * 5)


def spikes(b: Bars) -> tuple[np.ndarray, np.ndarray]:
    """(is a spike, can be judged) for every bar."""
    usual, recent = np.full(len(b), np.nan), np.full(len(b), np.nan)
    for m in np.unique(b.minute):
        i = np.flatnonzero(b.minute == m)
        if len(i) > DAYS:
            usual[i[DAYS:]] = np.median(np.lib.stride_tricks.sliding_window_view(b.volume[i], DAYS)[:-1], axis=1)
    total = np.r_[0, np.cumsum(b.volume)]
    recent[12:] = (total[12:-1] - total[:-13]) / 12
    known = (usual > 0) & (recent > 0)
    with np.errstate(invalid="ignore"):
        return known & (b.volume >= TIMES * usual) & (b.volume >= LOCAL * recent), known


def on_swing(b: Bars) -> tuple[np.ndarray, np.ndarray]:
    """For every bar: whether it trades at a swing price of the day, and at one that price had not passed since."""
    anyone, standing = np.zeros(len(b), bool), np.zeros(len(b), bool)
    starts = np.flatnonzero(np.r_[True, b.day[1:] != b.day[:-1]])
    for a, z in zip(starts, np.r_[starts[1:], len(b)], strict=True):
        high, low = b.high[a:z], b.low[a:z]
        for side, v in ((1, high), (-1, -low)):
            for x in range(SIDE, len(v) - SIDE - 1):
                if v[x] <= v[x - SIDE:x].max() or v[x] < v[x + 1:x + SIDE + 1].max():
                    continue
                later = x + SIDE + 1  # first bar that can know this swing
                touch = np.flatnonzero((low[later:] <= v[x] * side) & (high[later:] >= v[x] * side)) + later
                anyone[a + touch] = True
                past = np.flatnonzero(v[later:] > v[x])
                end = later + past[0] if len(past) else len(v)
                standing[a + touch[touch <= end]] = True
    return anyone, standing


def main(start: str = "2022-01-03", end: str = "2026-12-31") -> None:
    store = BarStore()
    print(f"{'market':8}{'spikes':>8} | {'at a standing swing':>20}{'same-size bars':>16} | {'at any swing':>14}{'same-size bars':>16}")
    for s in MARKETS:
        b = five(store.get("mt5", s, "1m", iso_to_day(start) - 60, iso_to_day(end)))
        hit, known = spikes(b)
        anyone, standing = on_swing(b)
        days = Days.from_bars(b)
        atr = np.r_[np.nan, days.atr(20)[:-1]][np.searchsorted(days.day, b.day)]
        size = (b.high - b.low) / atr
        use = known & np.isfinite(size) & (b.day >= iso_to_day(start))
        spike, plain = np.flatnonzero(use & hit), np.flatnonzero(use & ~hit)
        # every spike is compared with the 50 ordinary bars closest to it in size
        plain = plain[np.argsort(size[plain], kind="stable")]
        at = np.clip(np.searchsorted(size[plain], size[spike]), 25, len(plain) - 25)
        like = [np.mean([np.r_[0, np.cumsum(v[plain])][at + 25] - np.r_[0, np.cumsum(v[plain])][at - 25]]) / 50 for v in (standing, anyone)]
        print(f"{s:8}{len(spike):8} | {standing[spike].mean():20.0%}{like[0]:16.0%} | {anyone[spike].mean():14.0%}{like[1]:16.0%}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
