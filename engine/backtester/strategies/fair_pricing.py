"""JJ Simon's Fair Pricing Theory on the 1-minute Nasdaq chart (video KHEQ5g55dQ4)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from ..bars import Bars, day_to_iso
from ..calendar_us import exchange_holidays, news_coverage, news_days
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy, minutes

NEWS, OPEN, AFTERNOON, EVENING = minutes("08:30"), minutes("09:30"), minutes("14:00"), minutes("17:00")
FUNDED_STOPS = (75.0, 50.0, 37.5, 25.0)  # the stops he names, widest first


@dataclass
class Chart:
    """What the chart shows so far for one market. It only ever moves forward, one finished bar at a time."""

    prev: tuple[float, float, float, float] | None = None
    before: tuple[float, float, float, float] | None = None
    swing_high: float | None = None  # latest wick beyond both neighbours that no candle has closed through yet
    swing_low: float | None = None
    fair: float | None = None
    before_news: float | None = None
    news: bool = False
    # today's trading
    shut: bool = False
    wide: bool = False
    session: int = -1
    losses: int = 0
    entry: tuple[int, float] | None = None

    def new_day(self, day: int, use_news: bool) -> None:
        self.fair = self.before_news = None
        self.news = use_news and day in news_days()
        self.shut = day in exchange_holidays()
        self.wide, self.session, self.losses = False, -1, 0

    def add(self, minute: int, bar: tuple[float, float, float, float]) -> tuple[int, set[int]]:
        """Take in a finished bar. Returns the direction of a displacement (0 for none) and the directions in which the
        bar closed through structure."""
        o, h, low, c = bar
        push, breaks = 0, set()
        if self.swing_high is not None and c > self.swing_high:
            breaks.add(1)
            self.swing_high = None
        if self.swing_low is not None and c < self.swing_low:
            breaks.add(-1)
            self.swing_low = None
        if self.prev is not None:
            po, ph, pl, pc = self.prev
            if abs(c - o) > abs(pc - po) > 0 and (c - o) * (pc - po) < 0:
                push = 1 if c > ph and c > o else -1 if c < pl and c < o else 0
            if self.before is not None:
                if ph > self.before[1] and ph > h:
                    self.swing_high = ph
                if pl < self.before[2] and pl < low:
                    self.swing_low = pl
        self.before, self.prev = self.prev, bar

        if minute < NEWS or minute >= EVENING:
            self.before_news = c
        elif minute == OPEN and not self.shut:
            self.fair = o
        if self.news and self.fair is not None and self.before_news is not None and low <= self.before_news <= h:
            self.fair, self.news = self.before_news, False  # the cash session traded back to the pre-news price
        return push, breaks


class FairPricing(Strategy):
    slug = "fair-pricing"
    video_id = "KHEQ5g55dQ4"
    name = "Fair Pricing (1-minute Nasdaq)"
    summary = ("Mark the 9:30 a.m. New York open as the fair price. Trade the opening candle’s direction once if it breaks "
               "structure, then trade back toward the fair price. Stop after three losses in a row.")
    markets = ("USTEC",)
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 0.28
    range_note = ("It trades several times a day, so a few months give a usable sample. MT5 serves as many 1-minute bars as "
                  "its “Max bars in chart” setting allows; Yahoo keeps about one month.")
    params = (
        Param("sessions", "Trade during", "choice", "morning", "He trades the first 90 minutes, and says the afternoon also works.",
              choices=(("morning", "New York morning, from 9:30"), ("both", "Morning, and afternoon from 2:00 p.m."))),
        Param("minutes", "New trades for (minutes)", "int", 90, "Counted from the start of each session.", min=5, max=150, step=5),
        Param("continuation", "Opening continuation trade", "bool", True,
              "The first trade follows the 9:30 candle if it closes through the last swing."),
        Param("signal", "Entry back to fair price", "choice", "either",
              "Displacement: a larger body of the opposite color that closes beyond the previous wick. Structure: a close "
              "through a wick that stands beyond its two neighbors.",
              choices=(("either", "Displacement or break of structure"), ("displacement", "Displacement only"),
                       ("structure", "Break of structure only"))),
        Param("news", "Use the pre-news price on 8:30 news days", "bool", True,
              "On jobs, CPI and PPI days the fair price moves to the last price before 8:30 once the cash session trades "
              "back to it."),
        Param("bracket", "Stop and target", "choice", "evaluation", "His evaluation template, or his funded-account method.",
              choices=(("evaluation", "Evaluation: fixed stop and target"), ("funded", "Funded: sized to the room left"))),
        Param("stop_points", "Stop (points)", "float", 25, "Also used by the continuation trade.", min=5, max=300, step=1,
              grid=(15, 25, 40, 60)),
        Param("target_points", "Target (points)", "float", 38, "Also used by the continuation trade.", min=5, max=600, step=1,
              grid=(25, 38, 60, 90)),
        Param("double_wide", "Double both after a wide opening candle", "bool", True,
              "If the 9:30 candle is larger than the stop, use twice the points and half the size, all day."),
        Param("reward_risk", "Target as a multiple of the stop", "float", 1.5,
              "The stop is the widest of 75, 50, 37.5 and 25 points whose target still fits the room.", min=0.5, max=5, step=0.1,
              show_when=("bracket", "funded")),
        Param("room_pct", "Room needed to fair price (%)", "float", 80,
              "Share of the target that must lie between the entry and the fair price.", min=0, max=300, step=5, grid=(80, 100, 150)),
        Param("max_losses", "Stop the session after losses in a row", "int", 3, "", min=1, max=20, step=1),
        Param("risk_pct", "Risk per trade (%)", "float", 1.0,
              "One contract and a 25-point stop is $500 on his $50,000 evaluation, which is 1%.", min=0.05, max=5, step=0.05),
        Param("risk_basis", "Risk measured on", "choice", "initial", "He keeps the dollar risk static.",
              choices=(("initial", "Starting capital"), ("equity", "Current equity"))),
        Param("flat_time", "Close leftover trades at (New York)", "time", "16:00", "", source="assumption"),
    )
    assumptions = (
        "Points are index points on the Nasdaq 100 CFD. They match points on the NQ futures he trades; the price level differs slightly.",
        "One position at a time. He spreads later signals over about 45 accounts, which a single account cannot copy.",
        "Entries fill at the open of the bar after the signal candle closes.",
        "The continuation needs the 9:30 candle itself to close through the latest unbroken swing. If it does not, there is no continuation that day.",
        "The opening candle’s size is its high minus its low.",
        "A swing level counts once. After a candle closes through it, a new swing has to form.",
        "News days are the jobs, CPI and PPI reports. Surprise news, such as a tweet, cannot be marked by rule and is left out.",
        "His 6 to 12 hour bias, his skipped trades and his early entries are judgment, so they are left out.",
        "The Asian and London sessions are left out, because he names no fair price for them.",
        "Days when the U.S. stock market is shut are skipped.",
        "The three-loss count includes the continuation trade and restarts in the afternoon session.",
    )

    def check(self) -> None:
        if not OPEN < minutes(self.p["flat_time"]) < EVENING:
            raise ValueError("Leftover trades must close between 9:31 a.m. and 4:59 p.m. New York.")

    def warmup_days(self) -> int:
        return 1

    def notes(self, start: int, end: int) -> list[tuple[str, str]]:
        first, last = news_coverage()
        if self.p["news"] and (start < first or end > last):
            return [("medium", f"The saved news calendar covers {day_to_iso(first)} to {day_to_iso(last)}. On other days the "
                               "9:30 open stays the fair price, even if there was scheduled news.")]
        return []

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        self.charts = {s: Chart() for s in symbols}
        self.flat = minutes(self.p["flat_time"])
        self.starts = (OPEN, AFTERNOON) if self.p["sessions"] == "both" else (OPEN,)

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        self.charts[symbol].new_day(day, self.p["news"])

    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        if ctx.position(symbol) is None:
            return
        if self.flat <= ctx.minute(symbol) < EVENING:
            ctx.close(symbol, "session_end")
        elif ctx.is_last_bar_of_day(symbol):
            ctx.close_at_end(symbol, "session_end")  # early close: no bar reaches the closing time

    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        chart, minute, bar = self.charts[symbol], ctx.minute(symbol), ctx.bar(symbol)
        push, breaks = chart.add(minute, bar)
        o, h, low, c = bar
        if minute == OPEN:
            chart.wide = self.p["double_wide"] and h - low > self.p["stop_points"]
        if chart.fair is None:
            return
        session = next((i for i, s in enumerate(self.starts) if s <= minute < s + self.p["minutes"]), -1)
        if session < 0 or minute + 1 >= self.flat:
            return
        if session != chart.session:
            chart.session, chart.losses = session, 0
        if ctx.position(symbol) is not None or chart.losses >= self.p["max_losses"]:
            return
        if minute == OPEN:
            side = (c > o) - (c < o)
            if self.p["continuation"] and side in breaks:
                self._enter(ctx, symbol, side, *self._fixed(chart), "continuation")
            return
        room, side = abs(chart.fair - c), 1 if chart.fair > c else -1
        if not (self.p["signal"] != "structure" and push == side or self.p["signal"] != "displacement" and side in breaks):
            return
        bracket = self._bracket(chart, room)
        if bracket is not None:
            self._enter(ctx, symbol, side, *bracket, "reversion")

    def _fixed(self, chart: Chart) -> tuple[float, float]:
        k = 2 if chart.wide else 1
        return self.p["stop_points"] * k, self.p["target_points"] * k

    def _bracket(self, chart: Chart, room: float) -> tuple[float, float] | None:
        """Stop and target for a trade back to fair price, or None when too little of the target is within reach."""
        options = [self._fixed(chart)] if self.p["bracket"] == "evaluation" else [
            (s, s * self.p["reward_risk"]) for s in FUNDED_STOPS]
        return next((x for x in options if room >= x[1] * self.p["room_pct"] / 100), None)

    def _enter(self, ctx: Context, symbol: str, side: int, stop: float, target: float, tag: str) -> None:
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        lots = ctx.lots_for_risk(symbol, risk, stop)
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=stop)
            return
        ctx.enter(EntryOrder(symbol, side, "market", lots, stop_distance=stop, target_distance=target, tag=tag))

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        chart = self.charts[symbol]
        if fill.kind == "entry":
            chart.entry = (fill.side, fill.price)
        elif chart.entry is not None:
            side, price = chart.entry
            chart.losses = chart.losses + 1 if side * (fill.price - price) < 0 else 0
            chart.entry = None

    def bar_lines(self, bars: Bars) -> list[dict[str, Any]]:
        chart, day, out = Chart(), -1, np.full(len(bars), np.nan)
        for i in range(len(bars)):
            if bars.day[i] != day:
                day = int(bars.day[i])
                chart.new_day(day, self.p["news"])
            minute = int(bars.minute[i])
            chart.add(minute, (bars.open[i], bars.high[i], bars.low[i], bars.close[i]))
            if chart.fair is not None and OPEN <= minute < self._flat_minute():
                out[i] = chart.fair
        return [{"name": "Fair price", "color": "#3b5b8c", "values": out}]

    def _flat_minute(self) -> int:
        return minutes(self.p["flat_time"])
