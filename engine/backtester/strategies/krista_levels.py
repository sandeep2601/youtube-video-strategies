"""Fit Mom Trader's range setups: the New York initial balance and the first two Asia hours (video LfSeAMzKjwM).

All four setups are the same event: price tests a level, then a candle closes back on the trade's side of it.
The rules are written for a long. A short uses the same code on a chart turned upside down (prices times -1).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..bars import Bars, day_to_iso
from ..calendar_us import exchange_holidays, fed_days, news_coverage, news_days
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy, minutes

EVENING = 18 * 60  # the futures day starts at 6:00 p.m. New York; times below are minutes after that
ASIA, NEW_YORK = (0, 120), (930, 990)  # 6:00 to 8:00 p.m. and 9:30 to 10:30 a.m.
LONDON = (480, 660)  # 2:00 to 5:00 a.m.
CASH_CLOSE = 1320  # 4:00 p.m.
WHOLE_DAY = ("XAUUSD", "XAGUSD")  # she profiles the full 23 hours of gold, but only New York hours of the Nasdaq
AWAY = 0.25  # share of the range that price must have moved from the midpoint before it "returns" to it
VOLUMES = 12  # candles behind "average volume"
Bar = tuple[float, float, float, float]


def elapsed(minute: int) -> int:
    return (minute - EVENING) % 1440


def flip(bar: Bar) -> Bar:
    o, h, low, c = bar
    return -o, -low, -h, -c


def value_area(high: np.ndarray, low: np.ndarray, volume: np.ndarray, rows: int = 100, share: float = 0.7) -> tuple[float, float, float] | None:
    """Low, busiest price and high of the area that holds 70% of the volume. Each bar's volume is spread over its range."""
    if len(high) == 0 or volume.sum() <= 0 or high.max() <= low.min():
        return None
    bottom, step = float(low.min()), float(high.max() - low.min()) / rows
    a = np.minimum(((low - bottom) / step).astype(int), rows - 1)
    b = np.minimum(((high - bottom) / step).astype(int), rows - 1)
    change = np.zeros(rows + 1)
    each = volume / (b - a + 1)
    np.add.at(change, a, each)
    np.add.at(change, b + 1, -each)
    row = np.cumsum(change)[:rows]
    i = j = busiest = int(np.argmax(row))
    held, wanted = row[i], share * row.sum()
    while held < wanted and (i > 0 or j < rows - 1):
        below, above = row[i - 1] if i > 0 else -1.0, row[j + 1] if j < rows - 1 else -1.0
        if above >= below:
            j, held = j + 1, held + above
        else:
            i, held = i - 1, held + below
    return bottom + i * step, bottom + (busiest + 0.5) * step, bottom + (j + 1) * step


@dataclass
class Setup:
    """A level to watch, in the view where the trade is a long."""

    tag: str
    side: int
    level: float
    target: float | None  # None: a multiple of the risk
    away: float | None = None  # distance above the level that readies it; None: a candle has to close above it
    armed: bool = False
    since: int | None = None  # when the current test began
    low: float = 0.0  # lowest price of the test

    def see(self, bar: Bar, t: int, limit: int) -> None:
        """Follow the price through one finished minute."""
        if self.since is not None and t - self.since >= limit:
            self.since, self.armed = None, False  # price did not turn in time
        if not self.armed and self.away is not None and bar[1] >= self.level + self.away:
            self.armed = True
        if self.since is not None:
            self.low = min(self.low, bar[2])
        elif self.armed and (bar[2] <= self.level if self.away is not None else bar[2] < self.level):
            self.since, self.low = t, bar[2]

    def turned(self, candle: Bar, part: float) -> bool:
        """Whether this finished candle ends the test with a close back above the level."""
        o, h, low, c = candle
        yes = self.since is not None and c > self.level and c > o and h - c <= part * (h - low)
        if yes:
            self.since, self.armed = None, False
        if not self.armed and self.away is None and self.since is None and c > self.level:
            self.armed = True
        return yes


@dataclass
class Session:
    asia: bool
    high: float = -np.inf
    low: float = np.inf
    first: float = 0.0
    last: float = 0.0
    bars: list[Bar] = field(default_factory=list)  # the minutes that make the range
    money: float = 0.0
    volume: float = 0.0
    setups: list[Setup] | None = None

    @property
    def middle(self) -> float:
        return (self.high + self.low) / 2

    @property
    def size(self) -> float:
        return self.high - self.low

    @property
    def vwap(self) -> float | None:
        return self.money / self.volume if self.volume > 0 else None

    def weigh(self, bar: Bar, volume: float) -> None:
        self.money += (bar[1] + bar[2] + bar[3]) / 3 * volume
        self.volume += volume

    def build(self, bar: Bar) -> None:
        if not self.bars:
            self.first = bar[0]
        self.bars.append(bar)
        self.high, self.low, self.last = max(self.high, bar[1]), min(self.low, bar[2]), bar[3]


@dataclass
class Market:
    asia: Session
    york: Session
    shut: bool = False
    news: bool = False
    candle: list[float] | None = None  # open, high, low, close, volume of the candle being built
    slot: int = -1
    volumes: deque[float] = field(default_factory=lambda: deque(maxlen=VOLUMES))
    entry: tuple[int, float] | None = None
    from_asia: bool = False
    # levels from earlier sessions
    day: list[tuple[float, float, float]] = field(default_factory=list)  # high, low and volume of each minute
    week: list[tuple[float, float, float]] = field(default_factory=list)
    week_id: int = -1
    day_levels: tuple[float, ...] = ()
    week_levels: tuple[float, ...] = ()
    london: tuple[float, float] | None = None


class KristaLevels(Strategy):
    slug = "krista-levels"
    video_id = "LfSeAMzKjwM"
    name = "Fit Mom Trader range setups (New York and Asia)"
    summary = ("Mark the first hour of New York and the first two hours of Asia. Fade a break that fails, or join the move when price "
               "returns to the midpoint in New York or to the broken edge in Asia. Two losses end the day.")
    markets = ("USTEC", "XAUUSD")
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 5
    range_note = "MT5 has 1-minute Nasdaq bars from late 2021. Gold goes back about as far."
    params = (
        Param("sessions", "Sessions", "choice", "both", "",
              choices=(("both", "New York and Asia"), ("ny", "New York only"), ("asia", "Asia only"))),
        Param("setups", "Setups", "choice", "both", "",
              choices=(("both", "Failed break and continuation"), ("fade", "Failed break only"), ("join", "Continuation only"))),
        Param("candle", "Signal candle", "choice", "5", "Her New York charts use 5-minute candles.",
              choices=(("1", "1 minute"), ("5", "5 minutes"), ("15", "15 minutes")), source="assumption"),
        Param("turn_minutes", "Price must turn within (minutes)", "int", 30,
              "Time from the first touch of the level to the close back. After that, the break counts as real.",
              min=1, max=240, step=5, source="assumption", grid=(15, 30, 60)),
        Param("close_part", "Signal candle closes in the best (%) of its range", "float", 50,
              "She wants an aggressive rejection. 100 accepts any candle that closes in the trade’s direction.",
              min=5, max=100, step=5, source="assumption", grid=(33, 50, 100)),
        Param("volume", "Signal candle volume (times the average)", "float", 0, "She checks volume but gives no number. 0 turns it off.",
              min=0, max=10, step=0.1, source="assumption"),
        Param("bias", "New York continuation follows", "choice", "hour", "She joins the direction of the first hour.",
              choices=(("hour", "The first hour’s direction"), ("any", "Either direction"))),
        Param("vwap", "New York continuation needs VWAP near the midpoint", "bool", True, "Every continuation she shows has it."),
        Param("near", "Near means within (% of the range)", "float", 15, "", min=1, max=100, step=1, source="assumption", grid=(10, 15, 30)),
        Param("key", "Failed breaks need an earlier level nearby", "bool", False,
              "Previous-day high or low, earlier value areas, or the London high or low. She calls this an A+ setup, not a must."),
        Param("min_reward", "Smallest target (multiple of the risk)", "float", 1, "", min=0, max=10, step=0.5, source="assumption", grid=(0, 1, 2)),
        Param("asia_reward", "Asia continuation target (multiple of the risk)", "float", 3, "She suggests 3 or 4.", min=0.5, max=20, step=0.5, grid=(2, 3, 4)),
        Param("news", "Skip New York on big news days", "bool", True, "Jobs, CPI, PPI and Federal Reserve decision days."),
        Param("lunch", "Skip 12:00 to 1:00 p.m.", "bool", False,
              "She avoids slow lunch hours, yet her September 18 example enters around 12:30."),
        Param("ny_last", "Last New York entry before", "time", "15:00", "She avoids the last hour."),
        Param("ny_flat", "Close New York trades at", "time", "16:00", "", source="assumption"),
        Param("asia_last", "Last Asia entry before", "time", "23:00", "", source="assumption"),
        Param("asia_flat", "Close Asia trades at", "time", "02:00", "", source="assumption"),
        Param("max_losses", "Losing trades that end the day", "int", 2, "Counted over all markets.", min=1, max=20, step=1),
        Param("risk_pct", "Risk per trade (%)", "float", 0.4, "$200 on a $50,000 account.", min=0.05, max=5, step=0.05),
        Param("risk_basis", "Risk measured on", "choice", "initial", "She keeps the dollar risk the same.",
              choices=(("initial", "Starting capital"), ("equity", "Current equity"))),
    )
    assumptions = (
        "The Nasdaq 100 and gold CFDs stand in for the futures she trades. Points match; the price level differs.",
        "Volume is the broker’s count of price changes. VWAP and value areas built from it differ from hers.",
        "The first hour points up when it closes above both its open and its midpoint, and down when it closes below both.",
        "For a continuation, price must first have been a quarter of the range away from the midpoint.",
        "The stop is one tick beyond the extreme of the test: the furthest price since the level was touched.",
        "Entries fill at the open of the next 1-minute bar after the signal candle closes.",
        "Asia uses the high and low from 6:00 to 8:00 p.m. New York all year. In winter, Tokyo opens at 7:00 p.m. New York.",
        "In Asia, a failed break aims for the middle of the range, as in New York. She gives no target for it.",
        "An Asia break counts once a candle closes beyond the edge. The trade is the first return to that edge that holds.",
        "Supply and demand zones, trades straight from earlier levels, and her sense of choppy price are judgment, so they are left out.",
        "Days when the U.S. stock market is shut are skipped.",
        "One position per market at a time. Open trades count toward the daily limit, so it cannot be passed.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def check(self) -> None:
        t = {k: elapsed(minutes(self.p[k])) for k in ("ny_last", "ny_flat", "asia_last", "asia_flat")}
        if not NEW_YORK[1] < t["ny_last"] <= t["ny_flat"] < 1380:
            raise ValueError("New York entries must end after 10:30 a.m., and trades must close by 4:59 p.m.")
        if not ASIA[1] < t["asia_last"] <= t["asia_flat"] <= NEW_YORK[0]:
            raise ValueError("Asia entries must end after 8:00 p.m., and trades must close by 9:30 a.m.")

    def warmup_days(self) -> int:
        return 1

    def notes(self, start: int, end: int) -> list[tuple[str, str]]:
        first, last = news_coverage()
        if self.p["news"] and self.p["sessions"] != "asia" and (start < first or end > last):
            return [("medium", f"The saved news calendar covers {day_to_iso(first)} to {day_to_iso(last)}. News days outside it are traded.")]
        return []

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        self.m = {s: Market(Session(True), Session(False)) for s in symbols}
        self.today, self.losses, self.live = -1, 0, set()
        self.tf = int(self.p["candle"])
        self.ends = {True: (elapsed(minutes(self.p["asia_last"])), elapsed(minutes(self.p["asia_flat"]))),
                     False: (elapsed(minutes(self.p["ny_last"])), elapsed(minutes(self.p["ny_flat"])))}

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        m = self.m[symbol]
        if day != self.today:
            self.today, self.losses = day, 0
        m.asia, m.york, m.candle, m.slot = Session(True), Session(False), None, -1
        m.shut = day in exchange_holidays()
        m.news = self.p["news"] and (day in news_days() or day in fed_days())
        if self.p["key"]:
            self._remember(m, day)

    @staticmethod
    def _remember(m: Market, day: int) -> None:
        if m.day:
            m.day_levels = value_area(*np.array(m.day).T) or ()
        week = (day + 3) // 7  # Monday to Sunday
        if week != m.week_id:
            m.week_levels = (value_area(*np.array(m.week).T) or ()) if m.week else ()
            m.week, m.week_id = [], week
        m.day, m.london = [], None

    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        if ctx.position(symbol) is None:
            return
        m, t = self.m[symbol], elapsed(ctx.minute(symbol))
        if t >= self.ends[m.from_asia][1]:
            ctx.close(symbol, "session_end")
            if m.entry is not None:  # the engine reports no fill for this kind of close
                self.losses += m.entry[0] * (ctx.open_price(symbol) - m.entry[1]) < 0
                m.entry = None
        elif ctx.is_last_bar_of_day(symbol):
            ctx.close_at_end(symbol, "session_end")  # early close: no bar reaches the closing time

    # ---------------------------------------------------------------- finished 1-minute bars
    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, bar, volume, t = self.m[symbol], ctx.bar(symbol), ctx.volume(symbol), elapsed(ctx.minute(symbol))
        if ctx.position(symbol) is None:
            self.live.discard(symbol)  # flat, and an order placed earlier is filled or refused by now
        if self.p["key"]:
            m.week.append((bar[1], bar[2], volume))
            if symbol in WHOLE_DAY or NEW_YORK[0] <= t < CASH_CLOSE:
                m.day.append((bar[1], bar[2], volume))
            if LONDON[0] <= t < LONDON[1]:
                m.london = (max(m.london[0], bar[1]), min(m.london[1], bar[2])) if m.london else (bar[1], bar[2])
        candle, amount = self._candle(m, bar, volume, t)
        average = sum(m.volumes) / len(m.volumes) if m.volumes else 0.0
        if candle is not None:
            m.volumes.append(amount)
        for s, (begin, ready) in ((m.asia, ASIA), (m.york, NEW_YORK)):
            if t < begin or t >= self.ends[s.asia][1] or self.p["sessions"] == ("ny" if s.asia else "asia"):
                continue
            s.weigh(bar, volume)
            if t < ready:
                s.build(bar)
                continue
            if s.setups is None:
                s.setups = self._setups(s) if len(s.bars) >= (ready - begin) / 2 and s.size > 0 else []
            for x in s.setups:
                x.see(bar if x.side > 0 else flip(bar), t, self.p["turn_minutes"])
            if candle is None:
                continue
            part = self.p["close_part"] / 100
            for x in s.setups:
                seen = candle if x.side > 0 else flip(candle)
                low = x.low
                if x.turned(seen, part) and amount >= self.p["volume"] * average:
                    self._enter(ctx, symbol, m, s, x, seen[3], low, t)

    def _candle(self, m: Market, bar: Bar, volume: float, t: int) -> tuple[Bar | None, float]:
        """Add a minute to the candle being built. Returns the candle when this minute completes it."""
        if t // self.tf != m.slot:
            m.slot, m.candle = t // self.tf, [*bar, 0.0]
        k = m.candle
        k[1], k[2], k[3], k[4] = max(k[1], bar[1]), min(k[2], bar[2]), bar[3], k[4] + volume
        return ((k[0], k[1], k[2], k[3]), k[4]) if t % self.tf == self.tf - 1 else (None, 0.0)

    def _setups(self, s: Session) -> list[Setup]:
        """The levels to watch once the range is complete."""
        out, fade, join = [], self.p["setups"] != "join", self.p["setups"] != "fade"
        lean = (s.last > max(s.first, s.middle)) - (s.last < min(s.first, s.middle))  # direction of the first hour
        for side in (1, -1):
            near, far = (s.low, s.high) if side > 0 else (-s.high, -s.low)
            middle = s.middle * side
            if fade:
                out.append(Setup("Asia_failed_break" if s.asia else "Failed_auction", side, near, middle, armed=True))
            if join and s.asia:
                out.append(Setup("Asia_retest", side, far, None))
            elif join and not s.asia and (self.p["bias"] == "any" or lean == side):
                x = Setup("Continuation", side, middle, far, away=AWAY * s.size)
                x.armed = self._was_away(s, x)
                out.append(x)
        return out

    @staticmethod
    def _was_away(s: Session, x: Setup) -> bool:
        """Whether price moved far enough from the midpoint after last touching it during the first hour."""
        for bar in reversed(s.bars):
            o, h, low, c = bar if x.side > 0 else flip(bar)
            if low <= x.level:
                return False
            if h >= x.level + x.away:
                return True
        return False

    # ---------------------------------------------------------------- entry
    def _enter(self, ctx: Context, symbol: str, m: Market, s: Session, x: Setup, close: float, low: float, t: int) -> None:
        if (m.shut or symbol in self.live or t + 1 >= self.ends[s.asia][0] or self.losses + len(self.live) >= self.p["max_losses"]
                or not s.asia and (m.news or self.p["lunch"] and 1080 <= t + 1 < 1140)):
            return
        room = self.p["near"] / 100 * s.size
        if x.tag == "Continuation" and self.p["vwap"] and (s.vwap is None or abs(s.vwap - s.middle) > room):
            return
        if self.p["key"] and x.tag in ("Failed_auction", "Asia_failed_break") and not any(
                low - room <= k * x.side <= x.level + room for k in self._keys(ctx, symbol, m, s)):
            return
        stop = low - ctx.instrument(symbol).tick_size
        distance = close - stop
        target = close + distance * self.p["asia_reward"] if x.target is None else x.target
        if target <= close or target - close < distance * self.p["min_reward"] - 1e-9:
            return
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, abs(close)))
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(distance, 6))
            return
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        m.from_asia = s.asia
        self.live.add(symbol)
        ctx.enter(EntryOrder(symbol, x.side, "market", lots, stop_level=stop * x.side, target_level=target * x.side, tag=x.tag))

    @staticmethod
    def _keys(ctx: Context, symbol: str, m: Market, s: Session) -> list[float]:
        found = [ctx.highest(symbol, 1), ctx.lowest(symbol, 1), *m.day_levels, *m.week_levels]
        if not s.asia and m.london:
            found += m.london
        return [k for k in found if k is not None]

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        if fill.kind == "entry":
            m.entry = (fill.side, fill.price)
        elif m.entry is not None:
            side, price = m.entry
            self.losses += side * (fill.price - price) < 0
            m.entry = None
            self.live.discard(symbol)

    # ---------------------------------------------------------------- chart
    def bar_lines(self, bars: Bars) -> list[dict[str, Any]]:
        lines = {k: np.full(len(bars), np.nan) for k in ("high", "middle", "low", "vwap")}
        day, sessions = -1, ()
        for i in range(len(bars)):
            if bars.day[i] != day:
                day = int(bars.day[i])
                sessions = ((Session(True), ASIA), (Session(False), NEW_YORK))
            t = elapsed(int(bars.minute[i]))
            bar = (float(bars.open[i]), float(bars.high[i]), float(bars.low[i]), float(bars.close[i]))
            for s, (begin, ready) in sessions:
                flat = elapsed(minutes(self.p["asia_flat" if s.asia else "ny_flat"]))
                if t < begin or t >= flat or self.p["sessions"] == ("ny" if s.asia else "asia"):
                    continue
                s.weigh(bar, float(bars.volume[i]))
                if t < ready:
                    s.build(bar)
                elif s.bars:
                    lines["high"][i], lines["middle"][i], lines["low"][i] = s.high, s.middle, s.low
                    lines["vwap"][i] = np.nan if s.vwap is None else s.vwap
        return [{"name": "Range high", "color": "#3b5b8c", "values": lines["high"]}, {"name": "Midpoint", "color": "#8a6d3b", "values": lines["middle"]},
                {"name": "Range low", "color": "#3b5b8c", "values": lines["low"]}, {"name": "VWAP", "color": "#7a4b8c", "values": lines["vwap"]}]
