"""JackTrades' power of three: trade the first wick of a new 4-hour candle on the 1-minute chart (video Wg7YE6z5NTE).

The rules are written for a long. A short uses the same code on a chart turned upside down (prices times -1).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from ..calendar_us import exchange_holidays
from ..engine import Context
from ..fills import EntryOrder
from .base import Param, Strategy
from .structure import Bar, Structure, gap

EVENING = 18 * 60  # the futures day starts at 6:00 p.m. New York, and so does its first 4-hour candle
CANDLE = 240
CANDLES = {"ny": (960,), "ny_pm": (960, 1200), "all": (0, 240, 480, 720, 960, 1200)}  # minutes after 6:00 p.m.
LAST = 1379  # 4:59 p.m.


@dataclass
class View:
    """What one direction needs to remember between candles."""

    side: int
    swings: Structure
    lows: list[float] = field(default_factory=list)  # today's swing lows that price has not traded below yet
    gaps: list[tuple[float, float]] = field(default_factory=list)  # gaps on larger charts, not touched yet


@dataclass
class Idea:
    """The new 4-hour candle, seen from one direction."""

    view: View
    open: float
    before: list[Bar]  # 1-minute bars just before the candle
    low: float = float("inf")
    at: int = -1  # position of the lowest bar
    bars: list[Bar] = field(default_factory=list)
    taken: float | None = None  # the deepest low that was swept
    ready: bool = False  # liquidity was taken: a sweep, or a tap of a gap on a larger chart


@dataclass
class Market:
    views: tuple[View, View]
    recent: deque[Bar]
    shut: bool = False
    day_open: float | None = None
    building: dict[int, tuple[int, Bar]] = field(default_factory=dict)  # larger candles being built
    built: dict[int, deque[Bar]] = field(default_factory=lambda: {n: deque(maxlen=3) for n in (5, 60, CANDLE)})
    candle: int = -1  # start of the 4-hour candle being traded
    ideas: list[Idea] = field(default_factory=list)
    trades: int = 0


def flip(bar: Bar) -> Bar:
    o, h, low, c = bar
    return -o, -low, -h, -c


class JackPo3(Strategy):
    slug = "jack-po3"
    video_id = "Wg7YE6z5NTE"
    name = "JackTrades 4-hour wick (power of three)"
    summary = ("When a new 4-hour candle opens at 10:00 a.m. New York, wait for its first push against the day’s direction to sweep a "
               "low or high. Enter once the 1-minute chart turns, with the stop at the 4-hour low or high.")
    markets = ("USTEC",)
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 5
    range_note = "At most one trade a day in the morning, so several years are needed. MT5 has 1-minute Nasdaq bars from late 2021."
    params = (
        Param("sessions", "4-hour candles to trade", "choice", "ny", "He trades New York, and says the others work when the trend is clear.",
              choices=(("ny", "10:00 a.m. New York"), ("ny_pm", "10:00 a.m. and 2:00 p.m."), ("all", "All six, around the clock"))),
        Param("bias", "Direction", "choice", "day", "He takes it from daily candles but gives no exact rule here. The first choice matches his October 19 example.",
              choices=(("day", "Today’s candle: above its open is long, below is short"),
                       ("previous", "Yesterday’s candle: a close beyond the day before, or a failed break"),
                       ("trend", "Above or below the 20-day average"), ("both", "No filter: whichever side confirms first")), source="assumption"),
        Param("liquidity", "The wick must reach", "choice", "either", "",
              choices=(("either", "A nearby low or high, or a gap on a larger chart"), ("sweep", "A nearby low or high only"),
                       ("gap", "A 5-minute, 1-hour or 4-hour gap only"))),
        Param("swing", "Nearby swing (minutes each side)", "int", 15,
              "The low or high of the previous 4-hour candle always counts. A swing must stand out for this long on both sides.",
              min=2, max=60, step=1, source="assumption", grid=(5, 15, 30)),
        Param("entry", "Entry", "choice", "reactive", "He waits for confirmation on more than half of his setups.",
              choices=(("reactive", "After a gap holds and delivery changes"), ("predictive", "As soon as price closes back above the swept low"))),
        Param("window", "Enter within (minutes of the candle’s open)", "int", 90, "His example enters after 10 minutes.", min=5, max=235, step=5,
              source="assumption", grid=(45, 90, 150)),
        Param("target_at", "Target", "choice", "range", "He aims for the other side of the range first, then adjusts it to the account.",
              choices=(("range", "Other side of the range before the wick"), ("multiple", "Multiple of the risk"))),
        Param("range_minutes", "Range starts before the candle’s open (minutes)", "int", 30, "", min=0, max=240, step=5, source="assumption",
              show_when=("target_at", "range"), grid=(10, 30, 60)),
        Param("reward_risk", "Target (multiple of the risk)", "float", 3, "His early-entry drawing shows 7.5.", min=0.5, max=20, step=0.5,
              source="assumption", show_when=("target_at", "multiple"), grid=(1, 2, 3, 5)),
        Param("min_reward", "Skip if the reward is below (multiple of the risk)", "float", 0,
              "His confirmed example had only 0.55, so 0 takes every setup.", min=0, max=10, step=0.05, source="assumption"),
        Param("max_trades", "Trades per 4-hour candle", "int", 1, "", min=1, max=10, step=1, source="assumption"),
        Param("risk_pct", "Risk per trade (%)", "float", 1.0, "He sizes to each prop account’s rules.", min=0.05, max=5, step=0.05, source="assumption"),
        Param("risk_basis", "Risk measured on", "choice", "equity", "",
              choices=(("equity", "Current equity"), ("initial", "Starting capital")), source="assumption"),
    )
    assumptions = (
        "The title says 1 hour, but his settings and rules use a 4-hour candle with 1-minute entries. This follows the rules.",
        "The Nasdaq 100 CFD stands in for the NQ futures he trades. Points match; the price level differs.",
        "4-hour candles start at 6:00 p.m., 10:00 p.m., 2:00, 6:00 and 10:00 a.m. and 2:00 p.m. New York.",
        "The wick that makes the 4-hour low must itself take a level or touch a gap, below the candle’s open. Each level or gap counts once.",
        "A gap holds as long as no 1-minute candle closes beyond its far edge.",
        "Delivery changes when a candle closes back beyond the open of the first candle in the unbroken run that made the low.",
        "Entries fill at the open of the next 1-minute bar.",
        "The stop is one tick beyond the 4-hour low or high at that moment.",
        "If price has already passed the target, there is no trade.",
        "A trade still open when the 4-hour candle ends is closed there.",
        "Whether price was ranging before the open is his judgment, so it is left out.",
        "With today’s candle as the direction, the 6:00 p.m. candle is skipped, because the day has just begun.",
        "Days when the U.S. stock market is shut are skipped.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
    )

    def warmup_days(self) -> int:
        return 20 if self.p["bias"] == "trend" else 2

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        n = self.p["swing"]
        keep = max(120, self.p["range_minutes"])
        self.m = {s: Market((View(1, Structure(n)), View(-1, Structure(n))), deque(maxlen=keep)) for s in symbols}
        self.starts = CANDLES[self.p["sessions"]]

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        m = self.m[symbol]
        m.shut, m.day_open, m.candle, m.ideas = day in exchange_holidays(), None, -1, []
        for v in m.views:
            v.lows = []

    @staticmethod
    def _elapsed(ctx: Context, symbol: str) -> int:
        return (ctx.minute(symbol) - EVENING) % 1440

    # ---------------------------------------------------------------- a new 4-hour candle
    def on_bar_open(self, ctx: Context, symbol: str) -> None:
        m, t = self.m[symbol], self._elapsed(ctx, symbol)
        if m.day_open is None:
            m.day_open = ctx.open_price(symbol)
        if m.candle >= 0 and t >= min(m.candle + CANDLE, LAST):
            if ctx.position(symbol) is not None:
                ctx.close(symbol, "session_end")
            m.candle, m.ideas = -1, []
        elif ctx.position(symbol) is not None and ctx.is_last_bar_of_day(symbol):
            ctx.close_at_end(symbol, "session_end")
        begin = t - t % CANDLE
        if m.candle != begin and begin in self.starts and t < begin + self.p["window"] and not m.shut:
            self._begin(ctx, symbol, m, begin)

    def _begin(self, ctx: Context, symbol: str, m: Market, begin: int) -> None:
        price = ctx.open_price(symbol)
        m.candle, m.trades, m.ideas = begin, 0, []
        side = self._bias(ctx, symbol, m, price)
        for v in m.views:
            if side in (v.side, 2):
                before = [b if v.side > 0 else flip(b) for b in m.recent]
                m.ideas.append(Idea(v, price * v.side, before))
                old = self._last_candle(m, v.side)
                if old is not None and old <= price * v.side:
                    v.lows.append(old)

    @staticmethod
    def _last_candle(m: Market, side: int) -> float | None:
        """Low of the 4-hour candle that just ended (it is finished by the first bar of the next one)."""
        bar = m.building[CANDLE][1] if CANDLE in m.building else None
        return None if bar is None else bar[2] if side > 0 else -bar[1]

    def _bias(self, ctx: Context, symbol: str, m: Market, price: float) -> int:
        """1 long, -1 short, 0 none, 2 both."""
        how = self.p["bias"]
        if how == "both":
            return 2
        if how == "day":
            return (price > m.day_open) - (price < m.day_open)
        days, n = ctx.days(symbol)
        if how == "trend":
            if n < 20:
                return 0
            average = float(days.close[n - 20:n].mean())
            return (price > average) - (price < average)
        if n < 2:
            return 0
        high, low, close = float(days.high[n - 2]), float(days.low[n - 2]), float(days.close[n - 1])
        if close > high or close < low:
            return 1 if close > high else -1
        up, down = float(days.high[n - 1]) > high, float(days.low[n - 1]) < low
        if up != down:  # went beyond one side and closed back inside
            return -1 if up else 1
        o = float(days.open[n - 1])
        return (close > o) - (close < o)

    # ---------------------------------------------------------------- finished 1-minute candles
    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, bar, t = self.m[symbol], ctx.bar(symbol), self._elapsed(ctx, symbol)
        for v in m.views:
            seen = bar if v.side > 0 else flip(bar)
            swept = [x for x in v.lows if seen[2] < x]
            if swept:
                v.lows = [x for x in v.lows if x not in swept]
            tapped = any(g[1] >= seen[2] for g in v.gaps)
            if tapped:
                v.gaps = [g for g in v.gaps if g[1] < seen[2]]
            old = v.swings.swing_low
            v.swings.add(seen)
            if v.swings.swing_low is not None and v.swings.swing_low != old:
                v.lows.append(v.swings.swing_low)
            for idea in m.ideas:
                if idea.view is v:
                    self._read(idea, seen, swept, tapped)
        self._larger(ctx, symbol, m, bar)
        m.recent.append(bar)
        if m.ideas and ctx.position(symbol) is None and m.trades < self.p["max_trades"] and t + 1 < m.candle + self.p["window"]:
            for idea in m.ideas:
                if idea.ready and self._confirmed(idea) and self._enter(ctx, symbol, m, idea):
                    break

    def _larger(self, ctx: Context, symbol: str, m: Market, bar: Bar) -> None:
        """Build 5-minute, 1-hour and 4-hour candles, and note the gaps they leave."""
        day, t = ctx.completed_days(symbol), self._elapsed(ctx, symbol)
        for size, done in m.built.items():
            slot = day * 1440 + t // size
            now = m.building.get(size)
            if now is not None and now[0] == slot:
                o, h, low, _ = now[1]
                m.building[size] = slot, (o, max(h, bar[1]), min(low, bar[2]), bar[3])
                continue
            m.building[size] = slot, bar
            if now is None:
                continue
            done.append(now[1])
            if len(done) == 3:
                for v in m.views:
                    a, c = (done[0], done[2]) if v.side > 0 else (flip(done[0]), flip(done[2]))
                    g = gap(a, c, 1)
                    # this bar already belongs to the next candle, so it may have touched the gap
                    if g and g[1] < (bar[2] if v.side > 0 else -bar[1]):
                        v.gaps = [*v.gaps[-99:], g]

    def _read(self, idea: Idea, bar: Bar, swept: list[float], tapped: bool) -> None:
        idea.bars.append(bar)
        if bar[2] >= idea.low:
            return  # a later, higher dip is not the wick
        idea.low, idea.at = bar[2], len(idea.bars) - 1
        if bar[2] >= idea.open:
            return
        use = self.p["liquidity"]
        if swept and use != "gap":
            idea.ready, idea.taken = True, min(swept) if idea.taken is None else min(idea.taken, *swept)
        if tapped and use != "sweep":
            idea.ready = True

    def _confirmed(self, idea: Idea) -> bool:
        b, k = idea.bars, idea.at
        close = b[-1][3]
        if self.p["entry"] == "predictive":
            return close > b[-1][0] and close < idea.open and (idea.taken is None or close > idea.taken)
        # where the unbroken run of falling candles into the low began
        line = idea.before + b[:k + 1]
        i = len(line) - 1
        if i > 0 and line[i][3] >= line[i][0]:
            i -= 1  # the low itself was made by a candle that already turned up
        start = line[-1][0]
        while i >= 0 and line[i][3] < line[i][0]:
            start = line[i][0]
            i -= 1
        if close <= start:
            return False
        for j in range(k + 2, len(b)):
            g = gap(b[j - 2], b[j], 1)
            if g and all(x[3] >= g[0] for x in b[j:]):
                return True
        return False

    def _enter(self, ctx: Context, symbol: str, m: Market, idea: Idea) -> bool:
        side, close = idea.view.side, idea.bars[-1][3]
        stop = idea.low - ctx.instrument(symbol).tick_size
        distance = close - stop
        if self.p["target_at"] == "multiple":
            target = close + distance * self.p["reward_risk"]
        else:
            n = self.p["range_minutes"]
            target = max(b[1] for b in (idea.before[-n:] if n else []) + idea.bars[:idea.at + 1])
        if target <= close or (target - close) / distance < self.p["min_reward"]:
            return False
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, abs(close)))
        m.trades += 1
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(distance, 6))
            return True
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        ctx.enter(EntryOrder(symbol, side, "market", lots, stop_level=stop * side, target_level=target * side, tag=self.p["entry"]))
        return True
