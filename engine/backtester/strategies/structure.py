"""Market structure read bar by bar: swings, breaks of structure, changes of character and fair value gaps.

Everything here uses finished bars only. A swing is known once the bars after it have closed, never earlier."""

from __future__ import annotations

from collections import deque

Bar = tuple[float, float, float, float]  # open, high, low, close


class Structure:
    """Tracks the last unbroken swing high and low, and the trend they define."""

    def __init__(self, n: int):
        self.n = n  # bars on each side that a swing must stand beyond
        self.highs: deque[float] = deque(maxlen=2 * n + 1)
        self.lows: deque[float] = deque(maxlen=2 * n + 1)
        self.swing_high: float | None = None
        self.swing_low: float | None = None
        self.trend = 0

    def add(self, bar: Bar) -> tuple[int, bool] | None:
        """Take in a finished bar. Returns (direction, whether it is a change of character) when it closes through a swing."""
        _, h, low, c = bar
        out = None
        if self.swing_high is not None and c > self.swing_high:
            out, self.swing_high = (1, self.trend == -1), None
        elif self.swing_low is not None and c < self.swing_low:
            out, self.swing_low = (-1, self.trend == 1), None
        if out is not None:
            self.trend = out[0]
        self.highs.append(h)
        self.lows.append(low)
        if len(self.highs) == 2 * self.n + 1:
            mid = self.highs[self.n]
            if mid == max(self.highs) and mid > c:
                self.swing_high = mid
            mid = self.lows[self.n]
            if mid == min(self.lows) and mid < c:
                self.swing_low = mid
        return out


def gap(first: Bar, third: Bar, side: int) -> tuple[float, float] | None:
    """The (low, high) edges of the space left between the wicks of a three-candle move, or None."""
    if side > 0:
        return (first[1], third[2]) if third[2] > first[1] else None
    return (third[1], first[2]) if third[1] < first[2] else None


def retraced(price: float, origin: float, extreme: float) -> float:
    """How far price has come back from the extreme toward the origin: 0 at the extreme, 1 at the origin."""
    return (extreme - price) / (extreme - origin) if extreme != origin else 0.0
