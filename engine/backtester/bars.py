"""Price bars and trading days.

Timestamps are UTC nanoseconds of the bar's start. Prices are treated as bid prices: buys pay the spread on top.
A trading day runs 17:00 to 17:00 New York, so Sunday evening belongs to Monday.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

NY = "America/New_York"
TF_MINUTES = {"1m": 1, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "4h": 240, "1d": 1440}
COLUMNS = ["open", "high", "low", "close", "volume", "spread"]


@dataclass
class Bars:
    """One market's bars. `day` is the trading day as an integer count of days since 1970-01-01."""

    symbol: str
    timeframe: str
    ts: np.ndarray
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    spread: np.ndarray  # price units, NaN when the source does not report it
    day: np.ndarray
    minute: np.ndarray  # New York minute of day at the bar's start
    provenance: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.ts)

    @property
    def tf_ns(self) -> int:
        return TF_MINUTES[self.timeframe] * 60_000_000_000

    @classmethod
    def from_frame(cls, symbol: str, timeframe: str, df: pd.DataFrame, provenance: dict | None = None) -> Bars:
        """`df` has a tz-aware DatetimeIndex and open/high/low/close, optionally volume and spread."""
        if df.index.tz is None:
            raise ValueError("bars need a timezone-aware index")
        df = df[~df.index.duplicated(keep="last")].sort_index()
        utc = df.index.tz_convert("UTC").as_unit("ns")
        n = len(df)
        if timeframe == "1d":
            # daily bars carry the exchange date as their label
            dates = df.index.tz_localize(None).normalize()
            minute = np.zeros(n, dtype=np.int64)
        else:
            local = df.index.tz_convert(NY)
            dates = (local.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            minute = np.asarray(local.hour * 60 + local.minute, dtype=np.int64)
        day = np.asarray(dates.as_unit("s").asi8 // 86_400, dtype=np.int64)
        col = lambda name, default: (  # noqa: E731
            df[name].to_numpy(dtype=float, copy=True) if name in df else np.full(n, default))
        # daily bars of every market share one timestamp per date, so markets advance together
        ts = day * 86_400_000_000_000 if timeframe == "1d" else np.asarray(utc.asi8, dtype=np.int64)
        return cls(symbol, timeframe, ts, col("open", np.nan), col("high", np.nan),
                   col("low", np.nan), col("close", np.nan), col("volume", 0.0), col("spread", np.nan), day, minute,
                   provenance or {})

    def slice(self, lo: int, hi: int) -> Bars:
        s = slice(lo, hi)
        return Bars(self.symbol, self.timeframe, self.ts[s], self.open[s], self.high[s], self.low[s], self.close[s],
                    self.volume[s], self.spread[s], self.day[s], self.minute[s], self.provenance)

    def until_day(self, last_day: int) -> Bars:
        return self.slice(0, int(np.searchsorted(self.day, last_day, side="right")))


@dataclass
class Days:
    """Completed trading days aggregated from bars, with cached indicators. Every indicator is causal: the value at
    index i uses days 0..i only."""

    day: np.ndarray
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    _cache: dict = field(default_factory=dict)

    @classmethod
    def from_bars(cls, bars: Bars) -> Days:
        if len(bars) == 0:
            e = np.empty(0)
            return cls(np.empty(0, dtype=np.int64), e, e, e, e)
        starts = np.flatnonzero(np.r_[True, np.diff(bars.day) != 0])
        ends = np.r_[starts[1:], len(bars)] - 1
        return cls(bars.day[starts], bars.open[starts], np.maximum.reduceat(bars.high, starts),
                   np.minimum.reduceat(bars.low, starts), bars.close[ends])

    def index_before(self, day: int) -> int:
        """Number of days completed before `day` starts."""
        return int(np.searchsorted(self.day, day, side="left"))

    def highest(self, n: int) -> np.ndarray:
        return self._get(("hh", n), lambda: _rolling(self.high, n, np.max))

    def lowest(self, n: int) -> np.ndarray:
        return self._get(("ll", n), lambda: _rolling(self.low, n, np.min))

    def atr(self, n: int) -> np.ndarray:
        return self._get(("atr", n), lambda: wilder_atr(self.high, self.low, self.close, n))

    def _get(self, key, make):
        if key not in self._cache:
            self._cache[key] = make()
        return self._cache[key]


def _rolling(a: np.ndarray, n: int, fn) -> np.ndarray:
    out = np.full(len(a), np.nan)
    if len(a) >= n:
        out[n - 1:] = fn(np.lib.stride_tricks.sliding_window_view(a, n), axis=1)
    return out


def wilder_atr(high: np.ndarray, low: np.ndarray, close: np.ndarray, n: int) -> np.ndarray:
    """Wilder's ATR: the first value is the simple mean of n true ranges, then (prev * (n - 1) + TR) / n."""
    out = np.full(len(close), np.nan)
    if len(close) < n:
        return out
    prev = np.r_[close[0], close[:-1]]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev), np.abs(low - prev)))
    tr[0] = high[0] - low[0]
    value = float(tr[:n].mean())
    out[n - 1] = value
    for i in range(n, len(close)):
        value = (value * (n - 1) + tr[i]) / n
        out[i] = value
    return out


def day_to_iso(day: int) -> str:
    return str(np.datetime64(int(day), "D"))


def iso_to_day(value: str) -> int:
    return int(np.datetime64(str(value)[:10], "D").astype(np.int64))
