"""Tori Trades' trend-line bounce (video TuXOgkcYw9E).

Her connected up lines, each starting at the last one's point B and steeper than it, with price never crossing them, are the
edges of one shape: the lower edge of the lows from the lowest low onward (a convex hull). Down lines mirror it on the highs.
The rules are written for a long. A short uses the same code on a chart turned upside down (prices times -1).
Time on the chart is counted in bars, as on TradingView, so nights and weekends take no space.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..bars import Bars, Days
from ..engine import Context
from ..fills import EntryOrder
from .base import Param, Strategy

ATR_DAYS = 20


@dataclass(frozen=True)
class Line:
    """A line through two lows, in the view where the trade is a long."""

    a: int  # bar numbers of point A and point B
    b: int
    low: float  # price at A
    slope: float  # per bar

    def at(self, i: Any) -> Any:
        return self.low + self.slope * (i - self.a)


class Hull:
    """The corners of the lower edge of the lows, from the lowest low of the window up to the last bar added."""

    def __init__(self, low: np.ndarray):
        self.low, self.points, self.last = low, [], -1

    def rebuild(self, first: int, last: int) -> None:
        """Start again with bars first..last, both included."""
        self.points, self.last = [], last
        if last >= first:
            part = self.low[first:last + 1]
            start = last - int(np.argmin(part[::-1]))  # the latest of equal lows
            for x, y in enumerate(self.low[start:last + 1].tolist(), start):
                self._push(x, y)

    def add(self, x: int) -> None:
        if x > self.last:
            self.last = x
            self._push(x, float(self.low[x]))

    def _push(self, x: int, y: float) -> None:
        p = self.points
        if p and y <= p[0][1]:
            p.clear()  # a new lowest low: every up line starts again from here
        while len(p) > 1 and (p[-1][1] - p[-2][1]) * (x - p[-1][0]) >= (y - p[-1][1]) * (p[-1][0] - p[-2][0]):
            p.pop()
        p.append((x, y))

    def lines(self, shortest: int):
        """Lines from the steepest and latest to the first, skipping short ones."""
        for (a, ya), (b, yb) in zip(self.points[-2::-1], self.points[:0:-1], strict=True):
            if b - a >= shortest:
                yield Line(a, b, ya, (yb - ya) / (b - a))


@dataclass
class View:
    """One direction of one market. Prices are turned upside down for shorts."""

    side: int
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    hull: Hull
    used: int = -1  # bar of the last signal

    @classmethod
    def of(cls, bars: Bars, side: int) -> View:
        o, h, low, c = (bars.open, bars.high, bars.low, bars.close) if side > 0 else (-bars.open, -bars.low, -bars.high, -bars.close)
        return cls(side, o, h, low, c, Hull(low))

    def bounce(self, i: int, near: float, away: float, shortest: int, turn: bool) -> Line | None:
        """The line that finished bar `i` came back to and held, if any."""
        if self.close[i] <= self.open[i] and turn:
            return None
        for line in self.hull.lines(shortest):
            level = line.at(i)
            if self.low[i] > level + near:
                return None  # older lines lie lower still
            x = np.arange(line.b + 1, i + 1)
            value = line.at(x)
            if (self.close[x] < value).any():
                continue  # a candle closed through it: this line is finished
            left = np.flatnonzero(self.high[x[:-1]] >= value[:-1] + away)
            if len(left) and x[left[-1]] > self.used:
                return line
        return None


@dataclass
class Plan:
    line: Line
    view: View
    near: float
    buffer: float


class ToriLines(Strategy):
    slug = "tori-lines"
    video_id = "TuXOgkcYw9E"
    name = "Tori Trades trend-line bounce"
    summary = ("Connect rising lows, or falling highs, without letting price cross the line. Trade the next bounce off it, keep the stop "
               "beyond the line, and hold until a candle closes through it.")
    markets = ("USOIL",)
    timeframes = ("5m", "15m", "1h")
    default_timeframe = "15m"
    default_source = "mt5"
    default_years = 5
    range_note = "Quant Tekel’s MT5 has 15-minute crude oil bars from September 2021."
    params = (
        Param("sides", "Trades", "choice", "both", "Her example is a long. She draws lines in both directions.",
              choices=(("both", "Longs and shorts"), ("long", "Longs only"), ("short", "Shorts only"))),
        Param("history", "Chart history (trading days)", "int", 60,
              "The first line starts at the lowest low or highest high of this window. She starts from everything on a monthly chart.",
              min=5, max=500, step=5, source="assumption", grid=(20, 60, 120)),
        Param("shortest", "Shortest line, point A to point B (bars)", "int", 24, "Shorter lines are skipped.",
              min=2, max=2000, step=1, source="assumption", grid=(12, 24, 96)),
        Param("near", "“Near the line” means within (% of a day’s range)", "float", 10,
              "Measured on the 20-day average true range. Her entry candle came within 9%.", min=0, max=100, step=1, source="assumption", grid=(5, 10, 20)),
        Param("away", "Price must first move away by (% of a day’s range)", "float", 40,
              "Price moved 43% away before her August 2026 entry. Without this, candles right after point B would count as a return.",
              min=1, max=500, step=5, source="assumption", grid=(20, 40, 80)),
        Param("signal", "Bounce", "choice", "turn", "She enters once price “bounced off” the line.",
              choices=(("turn", "Candle closes in the trade’s direction"), ("touch", "Any candle that holds the line")), source="assumption"),
        Param("buffer", "Stop beyond the line by (% of a day’s range)", "float", 2,
              "In her example the stop sits almost on the line, about 11% of a day’s range from the entry.", min=0, max=100, step=1, source="assumption", grid=(2, 5, 10)),
        Param("trail", "Move the stop", "choice", "near", "",
              choices=(("near", "Under each new swing low near the line"), ("any", "Under every new swing low"), ("off", "Never"))),
        Param("swing", "Bars on each side of a swing", "int", 5, "A swing is known only after this many more bars.",
              min=1, max=50, step=1, source="assumption"),
        Param("risk_pct", "Risk per trade (%)", "float", 0.4, "She trades one contract. Her $420 is 0.42% of $100,000.",
              min=0.05, max=5, step=0.05, source="assumption"),
        Param("risk_basis", "Risk measured on", "choice", "initial", "",
              choices=(("initial", "Starting capital"), ("equity", "Current equity")), source="assumption"),
    )
    assumptions = (
        "A crude oil CFD stands in for the futures she trades. Its price was about $0.70 lower than her contract in her August 2026 example.",
        "Lines are drawn by rule on the trading chart. Steps through the monthly to hourly charts lead to the same connected lines, so they are not drawn separately.",
        "A line needs two points, and the trade is a later return to it. She wants as many touches as possible but names no minimum.",
        "A wick through a line is allowed if the candle closes back. The line is then redrawn onto that low, like her small adjustments.",
        "Entries fill at the open of the next bar after the bounce candle closes. So do exits after a close through the line.",
        "The stop goes beyond the line or the bounce candle’s low, whichever is further.",
        "The line is fixed at entry and keeps rising or falling while the trade is open.",
        "One position per market at a time. Each return to a line is traded once.",
        "Trades stay open overnight and over weekends, as in her example, so overnight cost and gaps count.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def warmup_days(self) -> int:
        return max(self.p["history"], ATR_DAYS)

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        sides = {"both": (1, -1), "long": (1,), "short": (-1,)}[self.p["sides"]]
        self.views = {s: [View.of(ctx.bars(s)[0], side) for side in sides] for s in symbols}
        self.plan: dict[str, Plan | None] = dict.fromkeys(symbols)

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        days, done = ctx.days(symbol)
        bars, count = ctx.bars(symbol)
        first = int(np.searchsorted(bars.day, days.day[max(0, done - self.p["history"])], "left"))
        for v in self.views[symbol]:
            if not v.hull.points or v.hull.points[0][0] < first:
                v.hull.rebuild(first, count - 1 - self.p["swing"])

    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        i = ctx.bars(symbol)[1] - 1
        for v in self.views[symbol]:
            v.hull.add(i - self.p["swing"])
        if ctx.position(symbol) is not None:
            self._manage(ctx, symbol, i)
            return
        self.plan[symbol] = None
        atr = ctx.atr(symbol, ATR_DAYS)
        if atr is None:
            return
        near, away, buffer = (self.p[k] / 100 * atr for k in ("near", "away", "buffer"))
        for v in self.views[symbol]:
            line = v.bounce(i, near, away, self.p["shortest"], self.p["signal"] == "turn")
            if line is not None:
                v.used = i
                self._enter(ctx, symbol, Plan(line, v, near, buffer), i)
                return

    def _enter(self, ctx: Context, symbol: str, plan: Plan, i: int) -> None:
        v = plan.view
        close = float(v.close[i])
        stop = min(plan.line.at(i), float(v.low[i])) - max(plan.buffer, ctx.instrument(symbol).tick_size)
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, close - stop)
        lots = min(want, ctx.affordable_lots(symbol, abs(close)))
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(close - stop, 6))
            return
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        self.plan[symbol] = plan
        ctx.enter(EntryOrder(symbol, v.side, "market", lots, stop_level=stop * v.side, tag="Up_line" if v.side > 0 else "Down_line"))

    def _manage(self, ctx: Context, symbol: str, i: int) -> None:
        plan, pos = self.plan[symbol], ctx.position(symbol)
        v, level = plan.view, plan.line.at(i)
        if v.close[i] < level:
            ctx.close(symbol, "line_break")
            return
        k, p = self.p["swing"], i - self.p["swing"]
        if self.p["trail"] == "off" or ctx.bars(symbol)[0].ts[p] < pos.entry_ts or v.low[p] > v.low[p - k:i + 1].min():
            return
        if self.p["trail"] == "near" and v.low[p] > plan.line.at(p) + plan.near:
            return
        stop = min(float(v.low[p]), level) - max(plan.buffer, ctx.instrument(symbol).tick_size)
        if stop > pos.stop * v.side:
            ctx.move_stop(symbol, stop * v.side, "trail")

    # ---------------------------------------------------------------- chart
    def trade_lines(self, bars: Bars, trade: dict[str, Any]) -> list[dict[str, Any]]:
        i = int(np.searchsorted(bars.ts, trade["entry_ts"], "right")) - 2  # the bounce candle
        end = int(np.searchsorted(bars.ts, trade["exit_ts"], "right"))
        v, days = View.of(bars, trade["side"]), Days.from_bars(bars)
        done = days.index_before(int(bars.day[i]))
        v.hull.rebuild(int(np.searchsorted(bars.day, days.day[max(0, done - self.p["history"])], "left")), i - self.p["swing"])
        buffer = self.p["buffer"] / 100 * float(days.atr(ATR_DAYS)[done - 1])
        whole = [line for line in v.hull.lines(self.p["shortest"])
                 if (v.close[line.b + 1:i + 1] >= line.at(np.arange(line.b + 1, i + 1))).all()]
        values = np.full(len(bars), np.nan)
        if whole:  # several lines can be intact: the trade's own line is the one its stop was measured from
            line = min(whole, key=lambda x: abs(min(x.at(i), v.low[i]) - buffer - trade["stop"] * v.side))
            values[line.a:end] = line.at(np.arange(line.a, end)) * v.side
        return [{"name": "Trend line", "color": "#3b5b8c", "values": values}]
