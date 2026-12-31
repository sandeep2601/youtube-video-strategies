"""Craig Percoco's crypto scalping model: a 15-minute zone, then a 1-minute turn (video WZ2DSpOSXgQ)."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..engine import Context
from ..fills import EntryOrder, Fill
from .base import Param, Strategy
from .structure import Bar, Structure, gap, retraced


@dataclass
class Leg:
    """The 15-minute move that followed a change of character, with the gaps price has not come back to."""

    side: int
    origin: float
    extreme: float
    gaps: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class Hunt:
    """Price has reached a 15-minute zone. Watch the 1-minute chart for the turn."""

    side: int
    left: int  # minutes before the idea expires
    bars: list[Bar]  # 1-minute bars from the deepest point on
    turned: bool = False
    ordered: bool = False


@dataclass
class Market:
    slow: Structure
    fast: Structure
    bars15: list[Bar] = field(default_factory=list)
    part: list[float] | None = None  # the 15-minute bar being built
    slot: tuple[int, int] | None = None
    day: int = 0
    leg: Leg | None = None
    hunt: Hunt | None = None
    confirm: float | None = None  # closing beyond this price moves the stop to breakeven
    entry: float = 0.0


class PercocoScalp(Strategy):
    slug = "percoco-scalp"
    video_id = "WZ2DSpOSXgQ"
    name = "Percoco crypto scalp (15m zone, 1m entry)"
    summary = ("After a 15-minute change of character, wait for price to return to an untouched fair value gap in the cheaper "
               "half of the move. When the 1-minute chart turns, enter at the middle of a 1-minute gap and aim for 1:4.")
    markets = ("BTCUSD",)
    timeframes = ("1m",)
    default_timeframe = "1m"
    default_source = "mt5"
    default_years = 3.8
    range_note = ("His 25% win rate depends on a few large winners, so a short test says little. MT5 has several years of "
                  "1-minute Bitcoin bars; Yahoo keeps about one month.")
    params = (
        Param("swing_slow", "15-minute swing (bars each side)", "int", 5, "A swing must stand beyond this many bars on both sides.",
              min=1, max=30, step=1, source="assumption", grid=(3, 5, 8)),
        Param("swing_fast", "1-minute swing (bars each side)", "int", 5, "The same for the 1-minute chart.",
              min=1, max=30, step=1, source="assumption", grid=(3, 5, 8)),
        Param("discount_pct", "Zone and entry at least this far back (%)", "float", 50,
              "50 is the cheaper half for a long and the dearer half for a short.", min=0, max=90, step=1),
        Param("prefer_pct", "Preferred retracement (%)", "float", 61.8, "With several 1-minute gaps, the one nearest to this is used.",
              min=0, max=100, step=0.1),
        Param("stop_at", "Stop", "choice", "sweep", "He calls the first one safer and the second one tighter.",
              choices=(("sweep", "Beyond the sweep"), ("block", "Beyond the order block"))),
        Param("reward_risk", "Target (multiple of the risk)", "float", 4, "", min=0.5, max=20, step=0.5, grid=(2, 3, 4, 6)),
        Param("breakeven", "Move the stop to breakeven", "bool", True, "After a 1-minute close beyond the high or low made before the entry."),
        Param("wait_minutes", "Time for the 1-minute turn and entry (minutes)", "int", 120,
              "Counted from the moment price reaches the 15-minute zone.", min=5, max=1440, step=5, source="assumption"),
        Param("min_stop_pct", "Smallest stop (% of price)", "float", 0, "0 takes every setup. His Bitcoin example used 0.25%.",
              min=0, max=5, step=0.01, source="assumption"),
        Param("risk_pct", "Risk per trade (%)", "float", 1.0, "He risks $2,000 a trade and does not give his account size.",
              min=0.05, max=5, step=0.05, source="assumption"),
        Param("risk_basis", "Risk measured on", "choice", "equity", "",
              choices=(("equity", "Current equity"), ("initial", "Starting capital")), source="assumption"),
    )
    assumptions = (
        "A break needs a candle to close beyond the swing. A wick through it is not enough.",
        "The 15-minute move runs from its lowest point before the change of character to its highest point since, reversed for shorts.",
        "A 15-minute gap counts once. The first touch uses it up, whether or not a trade follows.",
        "The 1-minute turn is a change of character: the first close through a swing against the 1-minute trend.",
        "The entry is a limit order at the middle of the gap. It is cancelled when the time runs out or the 15-minute idea fails.",
        "The order block is the last candle of the opposite color before the 1-minute move.",
        "The stop sits one tick beyond the chosen level.",
        "One position at a time in each market.",
        "The target is always a multiple of the risk. Holding for the next 15-minute gap, his alternative, is his choice trade by trade.",
        "The liquidity inflection line, previous-day levels and sessions are extra evidence he weighs by eye, so they are left out.",
        "If the account’s leverage cannot carry the planned size, the position is cut to what fits.",
        "He also trades Solana and Ethereum. This version tests Bitcoin.",
    )

    def start(self, ctx: Context, symbols: list[str]) -> None:
        self.initial = ctx.equity
        self.m = {s: Market(Structure(self.p["swing_slow"]), Structure(self.p["swing_fast"])) for s in symbols}

    def on_day(self, ctx: Context, symbol: str, day: int) -> None:
        self.m[symbol].day = day

    # ---------------------------------------------------------------- 15-minute chart
    def _build(self, ctx: Context, symbol: str, m: Market, minute: int, bar: Bar) -> None:
        slot = (m.day, minute // 15)
        if m.part is not None and slot != m.slot:
            self._slow(ctx, symbol, m)  # the last minutes of that bar never traded
        if m.part is None:
            m.part, m.slot = list(bar), slot
        else:
            m.part[1], m.part[2], m.part[3] = max(m.part[1], bar[1]), min(m.part[2], bar[2]), bar[3]
        if minute % 15 == 14:
            self._slow(ctx, symbol, m)

    def _slow(self, ctx: Context, symbol: str, m: Market) -> None:
        bar, m.part = tuple(m.part), None
        m.bars15.append(bar)
        del m.bars15[:-500]
        event = m.slow.add(bar)
        leg = m.leg
        if event is not None and event[1]:
            side = event[0]
            self._drop(ctx, symbol, m)
            # the move starts at the deepest point since the opposite extreme of the old trend
            recent = m.bars15[-self._reach(m, side):]
            k = min(range(len(recent)), key=lambda i: recent[i][2]) if side > 0 else max(range(len(recent)), key=lambda i: recent[i][1])
            move = recent[k:]
            m.leg = leg = Leg(side, move[0][2] if side > 0 else move[0][1],
                              max(b[1] for b in move) if side > 0 else min(b[2] for b in move))
            for i in range(2, len(move)):
                g = gap(move[i - 2], move[i], side)
                later = move[i + 1:]
                if g and not any(b[2] <= g[1] if side > 0 else b[1] >= g[0] for b in later):
                    leg.gaps.append(g)
        elif leg is not None and len(m.bars15) > 2:
            leg.extreme = max(leg.extreme, bar[1]) if leg.side > 0 else min(leg.extreme, bar[2])
            g = gap(m.bars15[-3], bar, leg.side)
            if g:
                leg.gaps.append(g)

    @staticmethod
    def _reach(m: Market, side: int) -> int:
        """Bars since the extreme that began the old trend: the highest high for a turn up, the lowest low for a turn down."""
        b = m.bars15
        old = m.leg
        if old is None or old.side == side:
            return min(len(b), 100)
        for i in range(len(b) - 1, -1, -1):
            if (b[i][1] >= old.origin) if side > 0 else (b[i][2] <= old.origin):
                return len(b) - i
        return len(b)

    # ---------------------------------------------------------------- 1-minute chart
    def on_bar_close(self, ctx: Context, symbol: str) -> None:
        m, bar = self.m[symbol], ctx.bar(symbol)
        event = m.fast.add(bar)
        if ctx.position(symbol) is not None:
            self._manage(ctx, symbol, m, bar)
        self._touch(ctx, symbol, m, bar)
        if m.hunt is not None:
            self._hunt(ctx, symbol, m, bar, event)
        self._build(ctx, symbol, m, ctx.minute(symbol), bar)

    def _drop(self, ctx: Context, symbol: str, m: Market) -> None:
        if m.hunt is not None:
            m.hunt = None
            ctx.cancel_entries(symbol)

    def _touch(self, ctx: Context, symbol: str, m: Market, bar: Bar) -> None:
        leg = m.leg
        if leg is None:
            return
        s = leg.side
        if (bar[3] - leg.origin) * s < 0:  # closed beyond the start of the move: the idea has failed
            self._drop(ctx, symbol, m)
            m.leg = None
            return
        if not leg.gaps:
            return
        hit = [g for g in leg.gaps if (bar[2] <= g[1] if s > 0 else bar[1] >= g[0])]
        if not hit:
            return
        leg.gaps = [g for g in leg.gaps if g not in hit]
        if ctx.position(symbol) is not None:
            return
        if any(retraced((g[0] + g[1]) / 2, leg.origin, leg.extreme) * 100 >= self.p["discount_pct"] for g in hit):
            if m.hunt is None:
                m.hunt = Hunt(s, self.p["wait_minutes"], [])
            elif not m.hunt.ordered:
                m.hunt.left = self.p["wait_minutes"]

    def _hunt(self, ctx: Context, symbol: str, m: Market, bar: Bar, event: tuple[int, bool] | None) -> None:
        h = m.hunt
        s = h.side
        h.left -= 1
        if h.left < 0:
            self._drop(ctx, symbol, m)
            return
        deeper = not h.bars or (bar[2] < h.bars[0][2] if s > 0 else bar[1] > h.bars[0][1])
        if deeper and not h.ordered:
            h.bars, h.turned = [bar], False  # a new low or high: the turn has to form again
            return
        h.bars.append(bar)
        if event == (s, True):
            h.turned = True
        if h.turned and not h.ordered:
            self._order(ctx, symbol, h)

    def _order(self, ctx: Context, symbol: str, h: Hunt) -> None:
        s, b = h.side, h.bars
        low = b[0][2] if s > 0 else b[0][1]
        top = max(x[1] for x in b) if s > 0 else min(x[2] for x in b)
        best = None
        for i in range(2, len(b)):
            g = gap(b[i - 2], b[i], s)
            if g is None:
                continue
            mid = (g[0] + g[1]) / 2
            back = retraced(mid, low, top) * 100
            if back < self.p["discount_pct"] or any((x[2] <= mid if s > 0 else x[1] >= mid) for x in b[i + 1:]):
                continue
            if best is None or abs(back - self.p["prefer_pct"]) < abs(best[1] - self.p["prefer_pct"]):
                best = (mid, back, i)
        if best is None:
            return
        entry, _, at = best
        level = low
        if self.p["stop_at"] == "block":
            block = next((x for x in reversed(b[:at]) if (x[3] < x[0] if s > 0 else x[3] > x[0])), b[0])
            level = block[2] if s > 0 else block[1]
        tick = ctx.instrument(symbol).tick_size
        stop = level - s * tick
        distance = (entry - stop) * s
        if distance <= 0 or distance < entry * self.p["min_stop_pct"] / 100:
            return
        risk = (self.initial if self.p["risk_basis"] == "initial" else ctx.equity) * self.p["risk_pct"] / 100
        want = ctx.lots_for_risk(symbol, risk, distance)
        lots = min(want, ctx.affordable_lots(symbol, entry))
        h.ordered = True
        if lots <= 0:
            ctx.log("TOO_SMALL", symbol, risk=round(risk, 2), stop_distance=round(distance, 6))
            return
        if lots < want:
            ctx.log("SIZE_CUT", symbol, wanted=want, used=lots)
        ctx.enter(EntryOrder(symbol, s, "limit", lots, level=entry, stop_level=stop,
                             target_distance=distance * self.p["reward_risk"], tag="gap_entry"))

    # ---------------------------------------------------------------- open trade
    def on_fill(self, ctx: Context, symbol: str, fill: Fill) -> None:
        m = self.m[symbol]
        if fill.kind == "entry":
            b = m.hunt.bars
            m.confirm = max(x[1] for x in b) if fill.side > 0 else min(x[2] for x in b)
            m.entry, m.hunt = fill.price, None
        else:
            m.confirm = None

    def _manage(self, ctx: Context, symbol: str, m: Market, bar: Bar) -> None:
        side = ctx.position(symbol).side
        if self.p["breakeven"] and m.confirm is not None and (bar[3] - m.confirm) * side > 0:
            ctx.move_stop(symbol, m.entry, "breakeven")
            m.confirm = None
