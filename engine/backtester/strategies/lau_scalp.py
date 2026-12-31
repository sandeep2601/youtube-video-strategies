"""Candace Lau's ICT scalp: sweep, inverted fair value gap, nearest liquidity (video UdOvnsSzeFc).

That episode covers her account rules and sends viewers to her Chart Fanatics session (-kGVL93XfyE) for the entry model,
so the entry, stop and target rules come from there.

The rules are written for a long. A short uses the same code on a chart turned upside down (prices times -1).
"""

from __future__ import annotations

from bisect import insort
from collections import deque
from dataclasses import dataclass, field

from ..calendar_us import exchange_holidays
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy
from .structure import Bar, Structure, gap

EVENING = 18 * 60  # the futures day starts at 6:00 p.m. New York; times below are minutes after that
ASIA, LONDON = (0, 360), (480, 660)  # 6:00 p.m. to midnight, 2:00 to 5:00 a.m.
NEW_YORK = 900  # 9:00 a.m.
AVERAGE = 20  # candles behind "average body"
KEEP = 60  # untouched levels remembered on each side
PRICE = 30_000  # Nasdaq level at which she quotes her stop sizes


@dataclass
class Turn:
    """A low was swept. Wait here for the candle that closes back through the gap the drop left behind."""

    low: float
    age: int = 0  # finished candles since the lowest one


@dataclass
class View:
    side: int
    swings: Structure
    minor: Structure
    lows: list[float] = field(default_factory=list)  # untouched swing lows, sorted
    keys: list[float] = field(default_factory=list)  # untouched session and day lows, sorted
    small: list[float] = field(default_factory=list)  # untouched minor swing lows, sorted
    session: float | None = None  # low of the session being built
    turn: Turn | None = None


@dataclass
class Market:
    views: tuple[View, View]
    recent: deque[Bar]
    bodies: deque[float] = field(default_factory=lambda: deque(maxlen=AVERAGE))
    shut: bool = False
    range: tuple[float, float] | None = None  # high and low since 6:00 p.m.
    start_equity: float = 0.0
    waiting: tuple[View, float] | None = None  # a resting retest order: its view and target
    held: int = 0
    entry: float = 0.0
    tighten: bool = False


def flip(bar: Bar) -> Bar:
    o, h, low, c = bar
    return -o, -low, -h, -c


def take(levels: list[float], low: float) -> bool:
    """Remove every level that price has just traded below."""
    n = len(levels)
    while levels and low < levels[-1]:
        levels.pop()
    return len(levels) < n


def add(levels: list[float], x: float) -> None:
    insort(levels, x)
    if len(levels) > KEEP:
        del levels[0]  # the farthest one


class LauScalp(Strategy):
    slug = "lau-scalp"
    video_id = "UdOvnsSzeFc"
    name = "Candace Lau ICT scalp (sweep and inverted gap)"
    summary = ("In the London and New York opens, wait for price to run a clear high or low. Enter when a strong 1-minute candle closes "
               "back through the fair value gap left by that run, and aim for the nearest untouched liquidity at 1:2 or better.")
    markets = ("USTEC",)
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 5
    range_note = "MT5 has 1-minute Nasdaq bars from late 2021."
    params = (
        Param("sessions", "Sessions", "choice", "both", "",
              choices=(("both", "London and the New York open"), ("london", "London, 2:00 to 5:00 a.m. New York"), ("ny", "New York open, from 9:00 a.m."))),
        Param("ny_minutes", "New York entries for (minutes after 9:00)", "int", 90, "Her examples enter between about 9:10 and 9:50.",
              min=5, max=360, step=5, source="assumption", grid=(60, 90, 120)),
        Param("levels", "What must be swept", "choice", "all", "",
              choices=(("all", "A clear swing, or a session or previous-day high or low"), ("key", "Only session and previous-day highs and lows"))),
        Param("swing", "Clear swing (minutes each side)", "int", 15, "A high or low must stand out for this long on both sides.",
              min=2, max=60, step=1, source="assumption", grid=(5, 15, 30)),
        Param("entry", "Entry", "choice", "close", "She recommends waiting for the close. The early entry is her aggressive version.",
              choices=(("close", "When a candle closes beyond the gap"), ("retest", "When price then returns to the gap’s edge"),
                       ("early", "When a candle closes inside the gap"))),
        Param("strength", "Strong candle (times the average body)", "float", 1.5,
              "She wants displacement and a large candle, not a close one tick beyond. 0 accepts any candle.",
              min=0, max=10, step=0.1, source="assumption", grid=(0, 1.5, 2.5)),
        Param("turn_minutes", "Turn must come within (minutes of the low or high)", "int", 15, "", min=1, max=120, step=1,
              source="assumption", grid=(5, 15, 30)),
        Param("discount", "Buy only in the lower half of the day’s range, sell only in the upper half", "bool", True,
              "Premium and discount is step 2 of her model."),
        Param("bias", "Daily direction filter", "choice", "none", "She reads weekly and daily charts but gives no exact rule.",
              choices=(("none", "None"), ("trend", "Only with the 20-day average")), source="assumption"),
        Param("london_stop", "Largest stop in London (points)", "float", 25, "She says 20 to 25. A setup that needs more is skipped.", min=1, max=500, step=1),
        Param("ny_stop", "Largest stop in New York (points)", "float", 40, "She says 30 to 40.", min=1, max=500, step=1),
        Param("scale_stops", "Scale those stops with the price", "bool", True,
              "She quotes them for a Nasdaq near 30,000 and used 15 points in London when it was lower.", source="assumption"),
        Param("min_reward", "Smallest target (multiple of the risk)", "float", 2, "", min=0.5, max=20, step=0.5, grid=(1, 2, 3)),
        Param("pools", "Target", "choice", "any", "",
              choices=(("any", "Nearest untouched high or low, small swings included"), ("clear", "Nearest clear swing, session or day level"))),
        Param("protect", "After a small high or low on the way is taken", "choice", "swing", "She tightens the stop, not always to breakeven.",
              choices=(("swing", "Move the stop to the last small swing"), ("breakeven", "Move the stop to breakeven"), ("off", "Leave the stop"))),
        Param("max_hold", "Close after (minutes)", "int", 60, "She is usually out within 15 minutes in New York.", min=5, max=600, step=5,
              source="assumption", grid=(15, 60, 120)),
        Param("daily_loss", "Stop for the day at a loss of (%)", "float", 2, "Her $3,000 limit on a $150,000 account. 0 turns it off.", min=0, max=20, step=0.5),
        Param("daily_target", "Stop for the day at a profit of (%)", "float", 3, "Her $1,500 a day on a $50,000 account. 0 turns it off.",
              min=0, max=50, step=0.5),
        Param("risk_pct", "Risk per trade (%)", "float", 1.0, "About $500 on her $50,000 accounts.", min=0.05, max=5, step=0.05),
        Param("risk_basis", "Risk measured on", "choice", "equity", "",
              choices=(("equity", "Current equity"), ("initial", "Starting capital")), source="assumption"),
    )
    assumptions = (
        "This episode has no entry rule. The entry, stop and target follow her Chart Fanatics session, which the host refers to.",
        "The Nasdaq 100 CFD stands in for the NQ futures she trades. Points match; the price level differs.",
        "She confirms speed on 15-second and 1-second charts. This test sees 1-minute bars only.",
        "Asia runs from 6:00 p.m. to midnight New York, London from 2:00 to 5:00 a.m. The previous day runs from 5:00 p.m. to 5:00 p.m.",
        "The sweep may come shortly before the session, as in her 1:56 a.m. example. The entry must fall inside it.",
        "A level counts once. After price trades through it, it is used up.",
        "The gap must form no more than 15 minutes before the low or high of the sweep. The first close beyond it is the signal.",
        "If price goes deeper after the sweep, the wait for the turn starts again.",
        "Entries on a close fill at the open of the next 1-minute bar.",
        "The stop is one tick beyond the low or high of the sweep.",
        "Small swings stand out for 3 minutes on both sides.",
        "She closes most trades in full and takes part off early on late entries. This test always closes in full.",
        "She trades weaker setups with a smaller size. That grading is by eye, so every setup here gets the same risk.",
        "Hourly gaps, opening gaps, the midnight open and the S&P 500 comparison are extra support in her trades. They are left out.",
        "Days when the U.S. stock market is shut are skipped.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )
    LEG, SMALL = 15, 3

    def warmup_days(self) -> int:
        return 20 if self.p["bias"] == "trend" else 2

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        n = self.p["swing"]
        view = lambda side: View(side, Structure(n), Structure(self.SMALL))  # noqa: E731
        self.m = {s: Market((view(1), view(-1)), deque(maxlen=self.LEG + self.p["turn_minutes"] + 4)) for s in symbols}

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        m = self.m[symbol]
        m.shut, m.range, m.start_equity = day in exchange_holidays(), None, ctx.equity
        high, low = ctx.highest(symbol, 1), ctx.lowest(symbol, 1)
        now = ctx.open_price(symbol)
        for v, x in zip(m.views, (low, None if high is None else -high), strict=True):
            v.session = None
            if x is not None and x <= now * v.side:
                add(v.keys, x)

    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        if ctx.position(symbol) is not None and ctx.is_last_bar_of_day(symbol):
            ctx.close_at_end(symbol, "session_end")

    @staticmethod
    def _elapsed(ctx: Context, symbol: str) -> int:
        return (ctx.minute(symbol) - EVENING) % 1440

    def _session(self, t: int) -> str | None:
        """The session in which an order placed now would fill, one minute later."""
        t, which = t + 1, self.p["sessions"]
        if which != "ny" and LONDON[0] <= t < LONDON[1]:
            return "london"
        return "ny" if which != "london" and NEW_YORK <= t < NEW_YORK + self.p["ny_minutes"] else None

    # ---------------------------------------------------------------- finished 1-minute candles
    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, bar, t = self.m[symbol], ctx.bar(symbol), self._elapsed(ctx, symbol)
        average = sum(m.bodies) / len(m.bodies) if m.bodies else 0.0
        m.bodies.append(abs(bar[3] - bar[0]))
        m.recent.append(bar)
        m.range = (bar[1], bar[2]) if m.range is None else (max(m.range[0], bar[1]), min(m.range[1], bar[2]))
        swept, passed = [], []
        for v in m.views:
            a, b = self._levels(v, bar if v.side > 0 else flip(bar), t)
            swept.append(a)
            passed.append(b)
        pos = ctx.position(symbol)
        if pos is not None:
            i = 0 if pos.side > 0 else 1
            self._manage(ctx, symbol, m, m.views[i], bar[3] * pos.side, passed[1 - i])
        session = None if m.shut or pos is not None or self._done(ctx, m) else self._session(t)
        if m.waiting is not None:
            v, target = m.waiting
            top = bar[1] if v.side > 0 else -bar[2]
            if session is None or v.turn is None or v.turn.age + 1 >= self.p["turn_minutes"] or top >= target:
                ctx.cancel_entries(symbol)
                m.waiting = v.turn = None
        ordered = False
        for v, hit in zip(m.views, swept, strict=True):
            seen = bar if v.side > 0 else flip(bar)
            # sweeps are followed at any hour; only entries depend on the clock
            if hit and (v.turn is None or seen[2] < v.turn.low):
                v.turn = Turn(seen[2])
            elif v.turn is not None:
                v.turn = Turn(seen[2]) if seen[2] < v.turn.low else Turn(v.turn.low, v.turn.age + 1)
                if v.turn.age > self.p["turn_minutes"]:
                    v.turn = None
            if session is not None and v.turn is not None and m.waiting is None and not ordered:
                ordered = self._signal(ctx, symbol, m, v, seen, average, session)

    def _levels(self, v: View, bar: Bar, t: int) -> tuple[bool, bool]:
        """Update the untouched lows. Returns whether a level worth trading, and any level at all, was taken."""
        keys, lows, small = take(v.keys, bar[2]), take(v.lows, bar[2]), take(v.small, bar[2])
        for swings, levels in ((v.swings, v.lows), (v.minor, v.small)):
            old = swings.swing_low
            swings.add(bar)
            if swings.swing_low is not None and swings.swing_low != old:
                add(levels, swings.swing_low)
        for begin, end in (ASIA, LONDON):
            if begin <= t < end:
                v.session = bar[2] if v.session is None or t == begin else min(v.session, bar[2])
            elif t >= end and v.session is not None and t < end + 60:
                if v.session <= bar[2]:
                    add(v.keys, v.session)
                v.session = None
        return keys or lows and self.p["levels"] == "all", keys or lows or small

    def _done(self, ctx: Context, m: Market) -> bool:
        change = (ctx.equity / m.start_equity - 1) * 100 if m.start_equity > 0 else 0.0
        loss, target = self.p["daily_loss"], self.p["daily_target"]
        return (loss > 0 and change <= -loss + 1e-9) or (target > 0 and change >= target - 1e-9)

    # ---------------------------------------------------------------- entry
    def _signal(self, ctx: Context, symbol: str, m: Market, v: View, bar: Bar, average: float, session: str) -> bool:
        o, _, _, close = bar
        if close <= o or close - o < self.p["strength"] * average or not self._allowed(ctx, symbol, m, v, close):
            return False
        edge = self._edge(m, v, close)
        if edge is None:
            return False
        level = edge if self.p["entry"] == "retest" else close
        stop = v.turn.low - ctx.instrument(symbol).tick_size
        distance = level - stop
        largest = self.p["london_stop" if session == "london" else "ny_stop"]
        if self.p["scale_stops"]:
            largest *= abs(level) / PRICE
        if distance > largest:
            return False
        target = self._target(m, v, max(level, close), level + distance * self.p["min_reward"])
        if target is None:
            return False
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, abs(level)))
        if lots <= 0:
            v.turn = None
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(distance, 6))
            return True
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        order = EntryOrder(symbol, v.side, "market", lots, stop_level=stop * v.side, target_level=target * v.side, 
                           tag="London" if session == "london" else "New_York")
        if self.p["entry"] == "retest":
            order.kind, order.level = "limit", level * v.side
            m.waiting = v, target
        else:
            v.turn = None
        ctx.enter(order)
        return True

    def _allowed(self, ctx: Context, symbol: str, m: Market, v: View, close: float) -> bool:
        if self.p["discount"] and close >= (m.range[0] + m.range[1]) / 2 * v.side:
            return False
        if self.p["bias"] == "none":
            return True
        days, n = ctx.days(symbol)
        return n >= AVERAGE and close > float(days.close[n - AVERAGE:n].mean()) * v.side

    def _edge(self, m: Market, v: View, close: float) -> float | None:
        """Upper edge of a falling gap from the drop that this candle is the first to close through (or into)."""
        line = [b if v.side > 0 else flip(b) for b in m.recent]
        last = len(line) - 1
        first = max(2, last - v.turn.age - self.LEG)
        for i in range(last - 1, first - 1, -1):
            g = gap(line[i - 2], line[i], -1)
            if g is None:
                continue
            bottom, top = g
            if self.p["entry"] == "early":
                if bottom < close <= top and all(b[3] <= bottom for b in line[i:last]):
                    return top
            elif close > top and all(b[3] <= top for b in line[i:last]):
                return top
        return None

    def _target(self, m: Market, v: View, above: float, least: float) -> float | None:
        """The nearest untouched high that pays enough."""
        other = m.views[1] if v.side > 0 else m.views[0]
        pools = [other.keys, other.lows] + ([other.small] if self.p["pools"] == "any" else [])
        found = [next((-x for x in reversed(p) if -x >= least and -x > above), None) for p in pools]
        return min((x for x in found if x is not None), default=None)

    # ---------------------------------------------------------------- open trade
    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        m.held, m.tighten, m.waiting = 0, False, None
        if fill.kind == "entry":
            m.entry = fill.price
            for v in m.views:
                v.turn = None

    def _manage(self, ctx: Context, symbol: str, m: Market, v: View, close: float, passed: bool) -> None:
        pos, how = ctx.position(symbol), self.p["protect"]
        m.held += 1
        if m.held >= self.p["max_hold"]:
            ctx.close(symbol, "time_exit")
            return
        m.tighten |= passed
        if not m.tighten or how == "off":
            return
        if how == "breakeven":
            level = m.entry * v.side
        elif v.minor.swing_low is None:
            return
        else:
            level = v.minor.swing_low - ctx.instrument(symbol).tick_size
        if pos.stop * v.side < level < close:
            ctx.move_stop(symbol, level * v.side, "breakeven" if how == "breakeven" else "trailing_stop")
            m.tighten = False
