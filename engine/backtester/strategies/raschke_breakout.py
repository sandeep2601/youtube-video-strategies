"""Linda Raschke's volatility breakout on Titans Of Tomorrow (video caLSbXnkaj4): trade the move away from the session's open.

She names the parts (breakout from the open, small or large target, trail, time stop, two-day rhythm, even bets) but gives few numbers.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from ..bars import Bars, day_to_iso
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy

NEW_YORK = "America/New_York"
# local time zone, and the minutes of the day when the main session opens and closes
SESSIONS = {"GER40": ("Europe/Berlin", 540, 1050), "XAUUSD": (NEW_YORK, 510, 810), "XAGUSD": (NEW_YORK, 510, 810), "USOIL": (NEW_YORK, 540, 870)}
STOCKS = (NEW_YORK, 570, 960)
FIRST_HOUR = 60


@dataclass
class Market:
    minute: np.ndarray  # local minute of every bar
    opens: int
    closes: int
    kind: dict[int, int]  # trading day -> 1 for a low-to-high session, -1 for a high-to-low one
    lots: float = 0.0
    quarter: int = -1
    traded: bool = False
    closed: int = -1  # last trading day whose session close was handled
    sessions: int = 0  # session closes the position has lived through
    atr: float = 0.0  # average range when the trade was planned
    best: float = 0.0


def day_types(b: Bars, minute: np.ndarray, opens: int, closes: int) -> dict[int, int]:
    """Whether each session made its low or its high first. Only finished sessions may be looked up."""
    inside = np.flatnonzero((minute >= opens) & (minute < closes))
    out = {}
    if len(inside) == 0:
        return out
    starts = np.flatnonzero(np.r_[True, np.diff(b.day[inside]) != 0])
    for a, z in zip(starts, np.r_[starts[1:], len(inside)], strict=True):
        i = inside[a:z]
        high, low = int(np.argmax(b.high[i])), int(np.argmin(b.low[i]))
        out[int(b.day[i[0]])] = 1 if low < high else -1 if high < low else int(np.sign(b.close[i[-1]] - b.open[i[0]]))
    return out


class RaschkeBreakout(Strategy):
    slug = "raschke-breakout"
    video_id = "caLSbXnkaj4"
    name = "Linda Raschke volatility breakout (Titans Of Tomorrow)"
    summary = ("Buy when price rises a set share of its average daily range above the session's open, or sell when it falls that far below. Keep a "
               "profitable trade into the next day and close a losing one at the end of the session.")
    markets = ("US500", "USTEC", "GER40", "XAUUSD", "USOIL")
    timeframes = ("15m",)
    default_timeframe = "15m"
    default_source = "mt5"
    default_years = 5
    range_note = "MT5 has 15-minute bars for all five default markets from September 2021."
    params = (
        Param("entry", "Breakout from", "choice", "open", "She builds breakouts from the session’s open, and asks if price is outside the first hour’s range.",
              choices=(("open", "A distance from the session’s open"), ("hour", "The first hour’s high or low"))),
        Param("distance", "Distance from the open (% of a day’s range)", "float", 40, "Gives about the two trades a week in each market that she expects.",
              min=5, max=300, step=5, source="assumption", show_when=("entry", "open"), grid=(30, 40, 50)),
        Param("window", "Entry orders stay for (minutes)", "int", 150, "She warns about lunchtime. 150 minutes end at noon for US stocks.",
              min=15, max=720, step=15, source="assumption"),
        Param("rhythm", "Two-day rhythm", "choice", "off", "After two high-to-low days she looks for a low-to-high day.",
              choices=(("off", "Not used"), ("on", "Only trade against two days of one kind"))),
        Param("stop", "Stop distance (% of a day’s range)", "float", 40, "40 puts it back at the session’s open.", min=5, max=500, step=5, source="assumption", grid=(25, 40, 60)),
        Param("exit", "Exit", "choice", "next", "She says a trail is the best exit only about 15% of the time.",
              choices=(("next", "Keep winners into the next day"), ("day", "Always at the end of the session"), ("small", "Small target, else end of the session"),
                       ("large", "Large target, else time stop"), ("trail", "Trailing stop, else time stop"))),
        Param("small", "Small target (% of a day’s range)", "float", 50, "", min=5, max=500, step=5, show_when=("exit", "small")),
        Param("large", "Large target (% of a day’s range)", "float", 300, "", min=10, max=2000, step=10, show_when=("exit", "large")),
        Param("trail", "Trail distance (% of a day’s range)", "float", 250, "Wilder’s two and a half average ranges, which she quotes.",
              min=10, max=1000, step=10, show_when=("exit", "trail")),
        Param("hold", "Time stop: close after (more sessions)", "int", 1, "Used by every exit that keeps trades overnight. She keeps winners for a day or two.",
              min=1, max=60, step=1, grid=(1, 2, 5)),
        Param("atr_days", "Average range over (days)", "int", 10, "", min=2, max=100, step=1),
        Param("risk_pct", "Risk per trade (%)", "float", 0.5, "She sizes by average dollar range but names no percentage.", min=0.05, max=5, step=0.05, source="assumption"),
        Param("sizing", "Position size", "choice", "quarter", "She sets one unit per market at the start of each quarter and keeps it.",
              choices=(("quarter", "Reset each quarter"), ("trade", "Reset for every trade"))),
    )
    assumptions = (
        "The video describes this method in general terms and shows no dated trade. The exact numbers marked as assumptions are this project’s own.",
        "Sessions open at 9:30 New York for US indexes and crypto, 9:00 for crude oil, 8:30 for metals, and 9:00 Frankfurt for the DAX.",
        "They close at 16:00, 14:30, 13:30 and 17:30 Frankfurt. Entries and planned exits use these times.",
        "A day’s range is the average true range of the trading day from 17:00 to 17:00 New York.",
        "A market is traded at most once a day, in the direction that triggers first. The other order is then cancelled.",
        "A low-to-high day made its session low before its session high.",
        "A trade counts as a winner at the session’s close when the price is beyond its entry price.",
        "Her swing trades after a pullback and her seasonal positions are left out, because she gives no rules for them.",
        "Positions close in full. She says she is all in and all out.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def warmup_days(self) -> int:
        return self.p["atr_days"] + 2

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.m: dict[str, Market] = {}
        for s in symbols:
            zone, opens, closes = SESSIONS.get(s, STOCKS)
            b = ctx.bars(s)[0]
            local = pd.DatetimeIndex(b.ts, tz="UTC").tz_convert(zone)
            minute = np.asarray(local.hour * 60 + local.minute)
            self.m[s] = Market(minute, opens, closes, day_types(b, minute, opens, closes))

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        self.m[symbol].traded = False
        ctx.cancel_entries(symbol)

    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        m, (b, i) = self.m[symbol], ctx.bars(symbol)
        minute, day = int(m.minute[i]), int(b.day[i])
        last = ctx.is_last_bar_of_day(symbol)
        if ctx.position(symbol) is not None:
            if m.closes <= minute < m.closes + 60 and m.closed != day:  # the exact closing bar can be missing
                self._session_end(ctx, symbol, m, day, float(b.open[i]), at_end=False)
            elif last and m.opens <= minute < m.closes:  # a short day: no bar reaches the closing time
                self._session_end(ctx, symbol, m, day, float(b.open[i]), at_end=True)
            return
        begin = m.opens + (FIRST_HOUR if self.p["entry"] == "hour" else 0)
        if minute >= min(begin + self.p["window"], m.closes) or last:
            ctx.cancel_entries(symbol)
        elif minute == begin and not m.traded:
            self._plan(ctx, symbol, m, b, i, day)

    def _session_end(self, ctx: Context, symbol: str, m: Market, day: int, price: float, *, at_end: bool) -> None:
        pos = ctx.position(symbol)
        m.closed = day
        m.sessions += 1
        keeps = self.p["exit"] in ("large", "trail") or self.p["exit"] == "next" and (m.sessions > 1 or pos.side * (price - pos.entry_price) > 0)
        if not keeps or m.sessions > self.p["hold"]:
            reason = "session_end" if m.sessions == 1 else "time_exit"
            (ctx.close_at_end if at_end else ctx.close)(symbol, reason)

    def _plan(self, ctx: Context, symbol: str, m: Market, b: Bars, i: int, day: int) -> None:
        atr = ctx.atr(symbol, self.p["atr_days"])
        if atr is None:
            return
        sides = self._sides(ctx, symbol, m)
        if self.p["entry"] == "open":
            move = self.p["distance"] / 100 * atr
            levels = {1: float(b.open[i]) + move, -1: float(b.open[i]) - move}
        else:
            a = i
            while a > 0 and b.day[a - 1] == day and m.minute[a - 1] >= m.opens:
                a -= 1
            if a == i or m.minute[a] != m.opens:
                return
            levels = {1: float(b.high[a:i].max()), -1: float(b.low[a:i].min())}
        m.atr = atr
        stop, lots = self.p["stop"] / 100 * atr, self._unit(ctx, symbol, m, day, atr)
        if not sides:
            return
        size = min(lots, ctx.affordable_lots(symbol, float(b.open[i])))
        if size < lots or size <= 0:
            ctx.log("TOO_SMALL" if size <= 0 else "SIZE_CUT", symbol, wanted=lots, used=size)
        target = {"small": self.p["small"], "large": self.p["large"]}.get(self.p["exit"])
        for side in sides:
            if size > 0:
                ctx.enter(EntryOrder(symbol, side, "stop", size, level=levels[side], stop_distance=stop,
                                     target_distance=target / 100 * atr if target else None, tag="Breakout_up" if side > 0 else "Breakout_down"))

    def _sides(self, ctx: Context, symbol: str, m: Market) -> tuple[int, ...]:
        if self.p["rhythm"] == "off":
            return 1, -1
        days, n = ctx.days(symbol)
        recent = [m.kind.get(int(d), 0) for d in days.day[max(0, n - 2):n]]
        return (-recent[0],) if len(recent) == 2 and recent[0] == recent[1] != 0 else ()

    def _unit(self, ctx: Context, symbol: str, m: Market, day: int, atr: float) -> float:
        """Lots for one unit: the risk in money divided by the stop's distance, both as they were when the quarter began."""
        year, month = (int(x) for x in day_to_iso(day).split("-")[:2])
        quarter = year * 4 + (month - 1) // 3
        if quarter != m.quarter or self.p["sizing"] == "trade":
            m.quarter = quarter
            m.lots = ctx.lots_for_risk(symbol, ctx.equity * self.p["risk_pct"] / 100, self.p["stop"] / 100 * atr)
        return m.lots

    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        pos = ctx.position(symbol)
        if pos is None or self.p["exit"] != "trail":
            return
        m, (_, high, low, _) = self.m[symbol], ctx.bar(symbol)
        m.best = max(m.best, high * pos.side, low * pos.side)
        stop = m.best - self.p["trail"] / 100 * m.atr
        if stop > pos.stop * pos.side:
            ctx.move_stop(symbol, stop * pos.side, "trail")

    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        if fill.kind == "entry":
            m.traded, m.sessions, m.best = True, 0, fill.chart_price * fill.side

    # ---------------------------------------------------------------- chart
    def trade_lines(self, bars: Bars, trade: dict[str, Any]) -> list[dict[str, Any]]:
        """The session's open and the level that was broken, on the day of the trade."""
        zone, opens, closes = SESSIONS.get(bars.symbol, STOCKS)
        local = pd.DatetimeIndex(bars.ts, tz="UTC").tz_convert(zone)
        minute = np.asarray(local.hour * 60 + local.minute)
        day = bars.day[int(np.searchsorted(bars.ts, trade["entry_ts"], "right")) - 1]
        inside = np.flatnonzero((bars.day == day) & (minute >= opens) & (minute < closes))
        first, broken = np.full(len(bars), np.nan), np.full(len(bars), np.nan)
        if len(inside):
            first[inside], broken[inside] = bars.open[inside[0]], trade["entry_price"]
        return [{"name": "Session open", "color": "#3b5b8c", "values": first}, {"name": "Breakout", "color": "#b58a4a", "values": broken}]
