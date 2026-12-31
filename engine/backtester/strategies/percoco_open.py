"""Craig Percoco's New York open model: sweep, order block, fair value gap (video TFrBZwSBBnY).

Longs and shorts follow the same rules, so each market has two views of the chart. The short view turns prices upside
down (multiplies them by -1), and everything below can then be written for a long only.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from ..calendar_us import exchange_holidays
from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy, minutes
from .structure import Bar, Structure, gap

OPEN, EVENING = minutes("09:30"), minutes("17:00")
AVERAGE = 20  # candles behind "average candle size"


@dataclass
class Sweep:
    """Price traded below a low. Everything since the deepest point is kept to find the turn and the gap."""

    level: float  # the low that was taken
    low: float  # the deepest point since
    bars: list[Bar] = field(default_factory=list)  # from the deepest bar on
    impact: list[float] = field(default_factory=list)  # each bar's body against the average body before it
    outside: int = 0  # closes in a row below the level
    broken: float | None = None  # the swing high that a candle closed through
    ordered: bool = False


@dataclass
class View:
    side: int
    swings: Structure
    levels: list[float] = field(default_factory=list)  # lows of today that price has not traded below yet
    sweep: Sweep | None = None


@dataclass
class Market:
    views: tuple[View, View]
    bodies: deque[float] = field(default_factory=lambda: deque(maxlen=AVERAGE))
    ranges: deque[float] = field(default_factory=lambda: deque(maxlen=AVERAGE))
    shut: bool = False
    overnight: tuple[float, float] | None = None  # high, low since 5:00 p.m.
    confirm: float | None = None  # a close beyond this moves the stop to breakeven (in the view of the trade)
    entry: float = 0.0


class PercocoOpen(Strategy):
    slug = "percoco-open"
    video_id = "TFrBZwSBBnY"
    name = "Percoco New York open (sweep, order block, gap)"
    summary = ("After 9:30 a.m. New York, wait for price to run a low or high and snap back. When a strong move breaks structure "
               "and leaves a fair value gap, enter at the middle of the gap and aim for 1:4.")
    markets = ("US500", "ETHUSD")
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 3.8  # both markets
    range_note = ("MT5 has 1-minute Ethereum bars from about March 2023, and more for the S&P 500. Yahoo keeps about one month.")
    params = (
        Param("minutes", "New trades for (minutes after 9:30)", "int", 90, "His examples enter between 9:40 and about 10:40.",
              min=5, max=385, step=1, source="assumption", grid=(60, 90, 150)),
        Param("sweep_of", "What must be swept", "choice", "either", "He says a key low or high, and also shows recent swings.",
              choices=(("either", "A recent swing or a key level"), ("swing", "A recent 1-minute swing"),
                       ("key", "Only previous-day and overnight highs and lows"))),
        Param("swing", "Swing size (bars each side)", "int", 3,
              "A swing must stand beyond this many bars on both sides. 3 finds longs near his October 26 examples; 5 finds none that day.",
              min=1, max=30, step=1, source="assumption", grid=(2, 3, 5)),
        Param("return_bars", "Time to snap back (candles)", "int", 5, "More closes in a row beyond the level make it a real break, not a sweep.",
              min=0, max=60, step=1, source="assumption"),
        Param("impact", "Strong candle (times the average body)", "float", 1.5,
              "The candle that makes the gap must be at least this much larger than the 20 before it. 0 accepts any gap.",
              min=0, max=10, step=0.1, source="assumption", grid=(0, 1.5, 2.5)),
        Param("pick", "With several gaps, use", "choice", "inflection",
              "He picks the gap that his liquidity inflection line supports. The broken swing stands in for that line.",
              choices=(("inflection", "The one nearest the broken swing"), ("deepest", "The one nearest the sweep")), source="assumption"),
        Param("stop_at", "Stop", "choice", "auto", "He uses the order block when it is near, otherwise the candle that made the gap.",
              choices=(("auto", "Order block, or the gap candle if the block is far"), ("block", "Always beyond the order block"),
                       ("sweep", "Beyond the sweep"))),
        Param("block_max", "Order block is near within (average candles)", "float", 3, "Distance from the entry, in average candle heights.",
              min=0.5, max=20, step=0.5, source="assumption", show_when=("stop_at", "auto")),
        Param("target_at", "Target", "choice", "multiple", "For longer holds he watches the previous day’s high.",
              choices=(("multiple", "Multiple of the risk"), ("previous_day", "Previous-day high or low, if farther than the multiple"))),
        Param("reward_risk", "Target (multiple of the risk)", "float", 4, "", min=0.5, max=20, step=0.5, grid=(2, 3, 4, 6)),
        Param("breakeven", "Move the stop to breakeven", "bool", True, "After a close beyond the high or low made before the pullback."),
        Param("flat_time", "Close leftover trades at (New York)", "time", "16:00", "", source="assumption"),
        Param("min_stop_pct", "Smallest stop (% of price)", "float", 0,
              "0 takes every setup. His examples used about 0.06% on the S&P 500 and 0.26% on Ethereum.", min=0, max=5, step=0.01, source="assumption"),
        Param("risk_pct", "Risk per trade (%)", "float", 1.0, "He gives no rule for the position size.", min=0.05, max=5, step=0.05, source="assumption"),
        Param("risk_basis", "Risk measured on", "choice", "equity", "",
              choices=(("equity", "Current equity"), ("initial", "Starting capital")), source="assumption"),
    )
    assumptions = (
        "The S&P 500 CFD stands in for the MES futures he trades. Points match; the price level differs slightly.",
        "The sweep must happen at or after 9:30. Swings count from 5:00 p.m. the evening before.",
        "The previous day runs from 5:00 p.m. to 5:00 p.m. New York, for Ethereum too.",
        "A level counts once. After price trades through it, it is used up.",
        "If price goes deeper after the sweep, the turn and the gap have to form again.",
        "The structure shift is a close through the last unbroken swing on the other side.",
        "The order block is the last candle of the opposite color before the candle that makes the gap.",
        "The entry is a limit order at the middle of the gap. It is cancelled at the end of the entry window, or if price goes "
        "beyond the sweep.",
        "The stop sits one tick beyond the chosen level.",
        "One position at a time in each market. A newer setup in the other direction replaces a waiting order.",
        "Weekends and days when the U.S. stock market is shut are skipped, for Ethereum too.",
        "His private buy-zone diamond and his trailing by eye cannot be copied, so they are left out.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def check(self) -> None:
        self.flat = minutes(self.p["flat_time"])
        if not OPEN + self.p["minutes"] <= self.flat < EVENING:
            raise ValueError("Leftover trades must close after the entry window ends and before 5:00 p.m. New York.")

    def warmup_days(self) -> int:
        return 1

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        n = self.p["swing"]
        self.m = {s: Market((View(1, Structure(n)), View(-1, Structure(n)))) for s in symbols}

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        m = self.m[symbol]
        m.shut = day in exchange_holidays() or (day + 3) % 7 >= 5
        m.overnight = None
        for v in m.views:
            v.levels = []

    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        minute = ctx.minute(symbol)
        if minute == OPEN and self.p["sweep_of"] != "swing":
            self._key_levels(ctx, symbol)
        if not OPEN <= minute < OPEN + self.p["minutes"]:
            for v in self.m[symbol].views:
                self._drop(ctx, symbol, v)
        if ctx.position(symbol) is None:
            return
        if self.flat <= minute < EVENING:
            ctx.close(symbol, "session_end")
        elif ctx.is_last_bar_of_day(symbol):
            ctx.close_at_end(symbol, "session_end")

    def _key_levels(self, ctx: Context, symbol: str) -> None:
        m = self.m[symbol]
        pairs = [(ctx.highest(symbol, 1), ctx.lowest(symbol, 1)), m.overnight or (None, None)]
        for high, low in pairs:
            now = ctx.open_price(symbol)
            if low is not None and low <= now:
                m.views[0].levels.append(low)
            if high is not None and high >= now:
                m.views[1].levels.append(-high)

    # ---------------------------------------------------------------- finished candles
    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, bar, minute = self.m[symbol], ctx.bar(symbol), ctx.minute(symbol)
        o, h, low, c = bar
        body = sum(m.bodies) / len(m.bodies) if m.bodies else 0.0
        impact = abs(c - o) / body if body > 0 else 0.0
        m.bodies.append(abs(c - o))
        m.ranges.append(h - low)
        if minute < OPEN or minute >= EVENING:
            m.overnight = (h, low) if m.overnight is None else (max(m.overnight[0], h), min(m.overnight[1], low))
        live = not m.shut and OPEN <= minute < OPEN + self.p["minutes"]
        pos = ctx.position(symbol)
        for v in m.views:
            seen = bar if v.side > 0 else (-o, -low, -h, -c)
            if pos is not None and pos.side == v.side:
                self._manage(ctx, symbol, m, seen)
            self._read(ctx, symbol, m, v, seen, impact, live, pos is None)

    def _read(self, ctx: Context, symbol: str, m: Market, v: View, bar: Bar, impact: float, live: bool, free: bool) -> None:
        old_high, old_low = v.swings.swing_high, v.swings.swing_low
        event = v.swings.add(bar)
        taken = [x for x in v.levels if bar[2] < x]
        if taken:
            v.levels = [x for x in v.levels if x not in taken]
        if self.p["sweep_of"] != "key" and v.swings.swing_low is not None and v.swings.swing_low != old_low:
            v.levels.append(v.swings.swing_low)
        if not live or not free:
            self._drop(ctx, symbol, v)
            return
        w = v.sweep
        if taken:
            if w is None:
                v.sweep = w = Sweep(min(taken), float("inf"))
            else:
                w.level = min(w.level, *taken)
        if w is None:
            return
        if bar[2] < w.low:  # deeper: the turn has to form again
            if w.ordered:
                ctx.cancel_entries(symbol)
            w.low, w.bars, w.impact, w.broken, w.ordered = bar[2], [bar], [impact], None, False
        else:
            w.bars.append(bar)
            w.impact.append(impact)
            if event is not None and event[0] > 0:
                w.broken = old_high
        w.outside = w.outside + 1 if bar[3] <= w.level else 0
        if w.outside > self.p["return_bars"]:
            self._drop(ctx, symbol, v)
        elif w.broken is not None and not w.ordered and w.outside == 0:
            self._order(ctx, symbol, m, v, w)

    @staticmethod
    def _drop(ctx: Context, symbol: str, v: View) -> None:
        if v.sweep is not None and v.sweep.ordered:
            ctx.cancel_entries(symbol)
        v.sweep = None

    def _order(self, ctx: Context, symbol: str, m: Market, v: View, w: Sweep) -> None:
        b, best = w.bars, None
        for i in range(2, len(b)):
            g = gap(b[i - 2], b[i], 1)
            if g is None or w.impact[i - 1] < self.p["impact"] or b[i - 1][3] <= b[i - 1][0]:
                continue
            mid = (g[0] + g[1]) / 2
            if any(x[2] <= mid for x in b[i + 1:]):
                continue
            rank = abs(mid - w.broken) if self.p["pick"] == "inflection" else mid
            if best is None or rank < best[0]:
                best = (rank, mid, i)
        if best is None:
            return
        _, entry, i = best
        tick = ctx.instrument(symbol).tick_size
        block = next((x for x in reversed(b[:i - 1]) if x[3] < x[0]), b[0])[2]
        level = w.low if self.p["stop_at"] == "sweep" else block
        if self.p["stop_at"] == "auto" and entry - block + tick > self.p["block_max"] * sum(m.ranges) / len(m.ranges) and b[i - 1][2] < entry:
            level = b[i - 1][2]
        stop = level - tick
        distance = entry - stop
        if distance < abs(entry) * self.p["min_stop_pct"] / 100:
            return
        target = entry + distance * self.p["reward_risk"]
        if self.p["target_at"] == "previous_day":
            far = ctx.highest(symbol, 1) if v.side > 0 else ctx.lowest(symbol, 1)
            target = max(target, far * v.side) if far is not None else target
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, abs(entry)))
        for other in m.views:
            if other is not v:
                self._drop(ctx, symbol, other)
        w.ordered = True
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(distance, 6))
            return
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        ctx.enter(EntryOrder(symbol, v.side, "limit", lots, level=entry * v.side, stop_level=stop * v.side,
                             target_level=target * v.side, tag="gap_entry"))

    # ---------------------------------------------------------------- open trade
    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        if fill.kind != "entry":
            m.confirm = None
            return
        v = m.views[0 if fill.side > 0 else 1]
        m.confirm, m.entry = max(x[1] for x in v.sweep.bars), fill.price
        for each in m.views:
            each.sweep = None

    def _manage(self, ctx: Context, symbol: str, m: Market, bar: Bar) -> None:
        if self.p["breakeven"] and m.confirm is not None and bar[3] > m.confirm:
            ctx.move_stop(symbol, m.entry, "breakeven")
            m.confirm = None
