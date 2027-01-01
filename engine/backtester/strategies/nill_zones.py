"""Patrick Nill's fair-value zones on IQCapital (video 2hyqdVF0JVk): trade the range, its breakout, and the failed break.

A zone is a pause after a large move: a "P" after a rally, a "B" after a drop. He keeps his drawing rules to himself, so the ones
here are this project's own. They are written for a P. A B uses the same code on a chart turned upside down (prices times -1).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..bars import Bars, Days
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy, minutes

ATR_DAYS, TREND_DAYS = 20, 10
EDGE = 0.10  # share of the zone's height that counts as its edge
BUFFER = 0.05  # stops sit this share of the zone's height beyond the level they protect
PAUSE = (450, 540)  # 7:30 to 9:00 a.m. New York, usually 1:30 to 3:00 p.m. in Frankfurt


@dataclass
class Zone:
    side: int  # 1 after a rally, -1 after a drop
    start: int  # bar of the move's extreme
    origin: float  # where the move began; prices are chart prices
    top: float
    bottom: float
    ready: int = -1
    broke: dict[int, float] = field(default_factory=dict)  # side -> far end of the first candle that closed outside
    far: dict[int, float] = field(default_factory=dict)  # side -> furthest price outside, in that direction's view
    armed: dict[int, bool] = field(default_factory=lambda: {1: False, -1: False})
    swept: float = 0.0  # furthest price of the last failed break, in the direction that failed
    told: bool = False

    @property
    def size(self) -> float:
        return self.top - self.bottom

    def edge(self, side: int) -> float:
        """The edge price leaves through in this direction, in that direction's view."""
        return self.top if side > 0 else -self.bottom

    def aim(self, side: int) -> float:
        """Target of a move out of the zone, in that direction's view: the start of the large move, or a copy of the move."""
        if side != self.side:
            return self.origin * side
        return self.edge(side) + abs((self.top if self.side > 0 else self.bottom) - self.origin)


@dataclass
class Draft:
    """A zone that is still forming, in the view where the large move was a rally."""

    start: int
    origin: float
    top: float
    bottom: float = np.inf
    touches: int = 1  # the top itself

    def add(self, h: float, low: float, c: float, widest: float) -> bool:
        """Follow one more bar. False when this is no zone."""
        if self.touches > 2 and c < self.bottom - EDGE * (self.top - self.bottom):
            return False  # it broke before it was ready
        self.bottom = min(self.bottom, low)
        if h > self.top:
            if c > self.top + EDGE * (self.top - self.bottom):
                return False  # the move went on
            self.top = h
        size = self.top - self.bottom
        if size > widest * (self.top - self.origin):
            return False
        if self.touches == 1 and c >= self.bottom + size / 2 and low > self.bottom:
            self.touches = 2  # the pullback has turned
        elif self.touches == 2 and low <= self.bottom:
            self.touches = 1  # it had not
        if self.touches == 2 and h >= self.top - EDGE * size:
            self.touches = 3
        return True


class Finder:
    """Finds zones after moves in one direction, bar by bar."""

    def __init__(self, bars: Bars, side: int, p: dict[str, Any]):
        self.side, self.p = side, p
        self.high, self.low, self.close = (bars.high, bars.low, bars.close) if side > 0 else (-bars.low, -bars.high, -bars.close)
        self.draft: Draft | None = None

    def add(self, i: int, atr: float) -> Zone | None:
        """Take finished bar `i`. Returns a zone when it becomes ready on this bar."""
        p, k = self.p, self.p["swing"]
        widest = p["widest"] / 100
        d = self.draft
        if d is not None and not d.add(float(self.high[i]), float(self.low[i]), float(self.close[i]), widest):
            d = self.draft = None
        x, back = i - k, p["move_bars"]
        if x >= back and (d is None or self.high[x] > d.top) and self.high[x] >= self.high[x - back:i + 1].max():
            origin = float(self.low[x - back:x + 1].min())
            if self.high[x] - origin >= p["move"] / 100 * atr:
                d = Draft(x, origin, float(self.high[x]))
                for j in range(x + 1, i + 1):
                    if d is not None and not d.add(float(self.high[j]), float(self.low[j]), float(self.close[j]), widest):
                        d = None
                self.draft = d
        if d is None or d.touches < 3 or i - d.start < p["age"]:
            return None
        self.draft = None
        top, bottom = (d.top, d.bottom) if self.side > 0 else (-d.bottom, -d.top)
        return Zone(self.side, d.start, d.origin * self.side, top, bottom, i)


@dataclass
class Market:
    finders: tuple[Finder, Finder]
    zone: Zone | None = None
    wait: tuple[EntryOrder, int, float] | None = None  # a breakout's limit order, its last bar, and the price that ends the wait
    entry: tuple[int, float] | None = None
    last: str = ""
    quiet: bool = False


class NillZones(Strategy):
    slug = "nill-zones"
    video_id = "2hyqdVF0JVk"
    name = "Patrick Nill fair-value zones (IQCapital)"
    summary = ("After a large move, wait for a range with three touches. Buy the bottom and sell the top, join a confirmed breakout when the "
               "reward is at least three times the risk, and buy a failed break down.")
    markets = ("GER40", "USOIL")
    timeframes = ("15m",)
    default_timeframe = "15m"
    default_source = "mt5"
    default_years = 5
    range_note = "MT5 has 15-minute DAX bars from 2019 and crude oil from September 2021. DAX nights appear only from late 2024."
    params = (
        Param("setups", "Setups", "choice", "all", "",
              choices=(("all", "Range, breakout and failed break"), ("range", "Range only"), ("breakout", "Breakout only"), ("reclaim", "Failed break only"))),
        Param("move", "Large move: at least (% of a day’s range)", "float", 100, "Measured on the 20-day average true range.",
              min=10, max=1000, step=10, source="assumption", grid=(75, 100, 150)),
        Param("move_bars", "Large move: within (bars)", "int", 96, "96 bars are 24 hours of trading.", min=4, max=1000, step=4, source="assumption"),
        Param("widest", "Zone height at most (% of the move)", "float", 50, "He likes small zones after large moves.",
              min=5, max=100, step=5, source="assumption", grid=(33, 50, 66)),
        Param("age", "Zone needs at least (bars)", "int", 32, "He wants a day, or half a day, on the 15-minute chart.",
              min=3, max=500, step=1, source="assumption", grid=(16, 32, 64)),
        Param("range_stop", "Range stop (% of the zone’s height)", "float", 20, "He gives 30 to 40 points for a 200-point zone.",
              min=2, max=100, step=1, grid=(15, 20, 30)),
        Param("breakout_entry", "Breakout entry", "choice", "limit", "He mostly leaves a limit order and hopes for a fill.",
              choices=(("limit", "Limit at the zone’s edge"), ("market", "Market after the confirmation"))),
        Param("breakout_wait", "Breakout limit stays for (bars)", "int", 32, "", min=1, max=500, step=1, source="assumption", show_when=("breakout_entry", "limit")),
        Param("reward", "Breakout and failed break: reward at least (times the risk)", "float", 3, "", min=0, max=20, step=0.5, grid=(2, 3, 4)),
        Param("reclaim_sides", "Failed breaks", "choice", "long", "He likes the long after a failed break down and rarely takes the short.",
              choices=(("long", "Longs only"), ("both", "Longs and shorts"))),
        Param("trail", "Move the stop beyond each new zone", "bool", True, "Not used on range trades."),
        Param("first", "First entry (New York time)", "time", "02:00", "8:00 a.m. in Frankfurt."),
        Param("last", "No entries from (New York time)", "time", "11:00", "5:00 p.m. in Frankfurt. He skips evenings.", source="assumption"),
        Param("pause", "No entries around 2:00 p.m. Frankfurt", "bool", True, "7:30 to 9:00 a.m. New York. He says the market often changes then."),
        Param("trend", "Stand aside after a two-week move above (%)", "float", 20, "He says such trends break this method.", min=1, max=500, step=1),
        Param("max_losses", "Losing trades that end the day", "int", 4, "Counted over all markets.", min=1, max=20, step=1),
        Param("swing", "Bars that confirm a swing", "int", 3, "", min=1, max=50, step=1, source="assumption"),
        Param("risk_pct", "Risk per trade (%)", "float", 0.5, "He sizes from the stop but names no percentage.", min=0.05, max=5, step=0.05, source="assumption"),
        Param("risk_basis", "Risk measured on", "choice", "initial", "", choices=(("initial", "Starting capital"), ("equity", "Current equity")), source="assumption"),
    )
    assumptions = (
        "He says his rules for drawing, widening and shrinking a zone are secret. Every zone rule here is this project’s own.",
        "The three touches are the end of the large move, the pullback that turns, and the return to the first edge.",
        "An edge is the outer 10% of the zone. Wicks widen a zone while it forms. Once ready, it stays fixed.",
        "The latest zone that is ready is the only one traded.",
        "Range trades rest a limit order at an edge after price has closed in the other half of the zone. The target is the other edge.",
        "A breakout is confirmed when a candle closes beyond the first breakout candle, or dips back into the zone and closes outside again.",
        "A breakout against the large move aims for where that move began. One with the move aims for a copy of it. The stop is beyond the far edge.",
        "A failed break is a close back inside before the breakout was confirmed. The stop is beyond the furthest price outside.",
        "He may take 30% off at the first objective. This test closes whole positions only.",
        "Volume profile, footprint and trades he closes early on feeling are left out.",
        "Trades stay open overnight and over weekends, because he says the best ones take two or three days.",
        "DAX profits are converted at a fixed euro rate.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def check(self) -> None:
        if minutes(self.p["first"]) >= minutes(self.p["last"]):
            raise ValueError("The first entry time must be before the last one.")

    def warmup_days(self) -> int:
        return ATR_DAYS + 1

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial, self.today, self.losses = ctx.equity, -1, 0
        self.m = {s: Market((Finder(ctx.bars(s)[0], 1, self.p), Finder(ctx.bars(s)[0], -1, self.p))) for s in symbols}
        self.window = minutes(self.p["first"]), minutes(self.p["last"])

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        if day != self.today:
            self.today, self.losses = day, 0
        days, n = ctx.days(symbol)
        self.m[symbol].quiet = n > TREND_DAYS and abs(days.close[n - 1] / days.close[n - 1 - TREND_DAYS] - 1) * 100 > self.p["trend"]

    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, atr, i = self.m[symbol], ctx.atr(symbol, ATR_DAYS), ctx.bars(symbol)[1] - 1
        if atr is None:
            return
        bar = ctx.bar(symbol)
        signal = self._follow(m, bar, i)
        for finder in m.finders:
            zone = finder.add(i, atr)
            if zone is not None:
                m.zone = zone
                if ctx.position(symbol) is not None and self.p["trail"] and m.last != "Range":
                    self._trail(ctx, symbol, zone, bar[3])
        ctx.cancel_entries(symbol)
        if ctx.position(symbol) is not None:
            m.wait = None
            return
        if m.wait is not None and (i >= m.wait[1] or bar[1 if m.wait[0].side > 0 else 2] * m.wait[0].side >= m.wait[2]):
            m.wait = None
        if signal is not None:
            self._plan(ctx, symbol, m, *signal, bar[3], i)
        minute = (ctx.minute(symbol) + 15) % 1440
        if (m.quiet or self.losses >= self.p["max_losses"] or not self.window[0] <= minute < self.window[1]
                or self.p["pause"] and PAUSE[0] <= minute < PAUSE[1]):
            if m.wait is not None and m.wait[0].kind == "market":
                m.wait = None
            return
        if m.wait is not None:
            ctx.enter(m.wait[0])
            if m.wait[0].kind == "market":
                m.wait = None
        elif self.p["setups"] in ("all", "range") and m.zone is not None and m.zone.bottom < bar[3] < m.zone.top:
            self._range(ctx, symbol, m.zone)

    # ---------------------------------------------------------------- the zone after it is ready
    def _follow(self, m: Market, bar: tuple[float, float, float, float], i: int) -> tuple[str, int, Zone] | None:
        """What this finished bar means for the ready zone: a confirmed breakout, a failed break, or nothing."""
        z, found = m.zone, None
        if z is None:
            return None
        o, h, low, c = bar
        for side in (1, -1):
            edge, close, begin = z.edge(side), c * side, o * side
            high, back = (h, low) if side > 0 else (-low, -h)
            if high > edge:
                z.far[side] = max(z.far.get(side, high), high)
            if close > edge:
                if side not in z.broke:
                    z.broke[side] = high
                elif close > z.broke[side] or back <= edge and close > begin:
                    m.zone = None
                    return "Breakout", side, z
            elif side in z.far:
                z.broke.pop(side, None)
                z.swept = z.far.pop(side)
                found = "Failed_break", -side, z
            if close > (z.top + z.bottom) / 2 * side:
                z.armed[side] = True  # price is far from this direction's entry edge, so the next return to it is a fresh one
        return found

    def _plan(self, ctx: Context, symbol: str, m: Market, kind: str, side: int, z: Zone, close: float, i: int) -> None:
        setups, pad = self.p["setups"], max(BUFFER * z.size, ctx.instrument(symbol).tick_size)
        target = z.aim(side)
        if kind == "Breakout":
            if setups not in ("all", "breakout"):
                return
            limit = self.p["breakout_entry"] == "limit"
            entry, stop = z.edge(side) if limit else close * side, -z.edge(-side) - pad
        else:
            if setups not in ("all", "reclaim") or side < 0 and self.p["reclaim_sides"] == "long":
                return
            limit, entry, stop = False, close * side, -z.swept - pad
        if target - entry < self.p["reward"] * (entry - stop) or entry <= stop:
            return
        lots = self._lots(ctx, symbol, z, entry - stop, abs(entry))
        if lots > 0:
            order = EntryOrder(symbol, side, "limit" if limit else "market", lots, level=entry * side if limit else None,
                               stop_level=stop * side, target_level=target * side, tag=kind)
            m.wait = (order, i + self.p["breakout_wait"] if limit else i + 1, target)

    def _range(self, ctx: Context, symbol: str, z: Zone) -> None:
        distance = self.p["range_stop"] / 100 * z.size
        for side in (1, -1):
            if z.armed[side]:
                level = -z.edge(-side)
                lots = self._lots(ctx, symbol, z, distance, abs(level))
                if lots > 0:
                    ctx.enter(EntryOrder(symbol, side, "limit", lots, level=level * side, stop_level=(level - distance) * side,
                                         target_level=z.edge(side) * side, tag="Range"))

    def _lots(self, ctx: Context, symbol: str, z: Zone, distance: float, price: float) -> float:
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, price))
        if lots < want or lots <= 0:
            if not z.told:  # once for each zone; a resting order is placed again on every bar
                ctx.log("TOO_SMALL" if lots <= 0 else "SIZE_CUT", symbol, wanted=want, used=lots)
            z.told = True
        return lots

    def _trail(self, ctx: Context, symbol: str, z: Zone, close: float) -> None:
        pos = ctx.position(symbol)
        stop = -z.edge(-pos.side) - max(BUFFER * z.size, ctx.instrument(symbol).tick_size)
        if pos.stop * pos.side < stop < close * pos.side:
            ctx.move_stop(symbol, stop * pos.side, "trail")

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        if fill.kind == "entry":
            m.entry, m.last, m.wait = (fill.side, fill.price), fill.tag, None
            if m.zone is not None and fill.tag == "Range":
                m.zone.armed[fill.side] = False
        elif m.entry is not None:
            self.losses += m.entry[0] * (fill.price - m.entry[1]) < 0
            m.entry = None

    # ---------------------------------------------------------------- chart
    def trade_lines(self, bars: Bars, trade: dict[str, Any]) -> list[dict[str, Any]]:
        i = int(np.searchsorted(bars.ts, trade["entry_ts"], "right")) - 1
        days, zone = Days.from_bars(bars), None
        atr, finders = days.atr(ATR_DAYS), [Finder(bars, side, self.p) for side in (1, -1)]
        for j in range(max(0, i - 3000), i):
            n = days.index_before(int(bars.day[j]))
            for f in finders:
                zone = (f.add(j, float(atr[n - 1])) if n >= ATR_DAYS else None) or zone
        lines = [np.full(len(bars), np.nan) for _ in range(2)]
        if zone is not None:
            lines[0][zone.start:], lines[1][zone.start:] = zone.top, zone.bottom
        return [{"name": "Zone top", "color": "#3b5b8c", "values": lines[0]}, {"name": "Zone bottom", "color": "#3b5b8c", "values": lines[1]}]
