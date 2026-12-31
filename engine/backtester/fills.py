"""Order fills inside one bar.

A bar is replayed as a path of bid prices. The first point, and any point flagged as a jump, is an arrival: an order
whose level is already passed fills at that price (a gap). Moves between points are continuous: an order fills at its
own level, in the order the path reaches it.

A single bar does not say whether its high or its low came first. Both orders are replayed. When they give different
fills, finer bars decide if they are available, and otherwise the outcome that is worse for the account is used.

The same-candle approach follows the replay in the owner's IndianMarketBacktestEngine, extended here with bid/ask
prices, fractional lots and short positions.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

EPS = 1e-9
Point = tuple[float, bool, int]  # bid price, reached by a jump, timestamp


@dataclass
class EntryOrder:
    """A resting or market entry. Levels are chart (bid) prices when `on_chart` is set; otherwise a buy triggers when
    the ask reaches the level, as a broker's own buy order does."""

    symbol: str
    side: int  # 1 buy, -1 sell
    kind: str  # "stop" | "limit" | "market"
    lots: float
    level: float | None = None
    stop_distance: float | None = None  # from the fill price
    stop_level: float | None = None  # absolute; the tighter of the two applies
    target_distance: float | None = None
    target_level: float | None = None
    on_chart: bool = False
    tag: str = "entry"
    meta: dict = field(default_factory=dict)


@dataclass
class Position:
    symbol: str
    side: int
    lots: float
    entry_price: float
    entry_ts: int
    stop: float | None = None
    stop_tag: str = "stop"
    target: float | None = None
    meta: dict = field(default_factory=dict)


@dataclass
class Fill:
    kind: str  # "entry" | "exit"
    side: int  # side of this transaction
    lots: float
    price: float
    chart_price: float
    ts: int
    tag: str
    gap: bool
    slippage: float  # price units, always >= 0
    spread: float
    order: EntryOrder | None = None
    ambiguous: bool = False
    detail: bool = False  # finer bars decided the order of events


@dataclass
class State:
    position: Position | None
    orders: list[EntryOrder]
    fills: list[Fill] = field(default_factory=list)

    def copy(self) -> State:
        return State(replace(self.position) if self.position else None, list(self.orders), list(self.fills))


def exit_levels(pos: Position, spread: float) -> list[tuple[float, bool, str]]:
    """(bid level, triggers on the way down, tag) for the position's stop and target."""
    out = []
    if pos.side > 0:
        if pos.stop is not None:
            out.append((pos.stop, True, pos.stop_tag))
        if pos.target is not None:
            out.append((pos.target, False, "target"))
    else:
        if pos.stop is not None:
            out.append((pos.stop - spread, False, pos.stop_tag))
        if pos.target is not None:
            out.append((pos.target - spread, True, "target"))
    return out


def entry_level(o: EntryOrder, spread: float) -> tuple[float, bool]:
    """(bid level, triggers on the way down)."""
    level = o.level if (o.side < 0 or o.on_chart) else o.level - spread
    return level, (o.kind == "limit") == (o.side > 0)


def _triggers(state: State, spread: float):
    if state.position is not None:
        for level, down, tag in exit_levels(state.position, spread):
            yield level, down, tag, None
    else:
        for o in state.orders:
            if o.kind != "market":
                level, down = entry_level(o, spread)
                yield level, down, o.tag, o


def may_trigger(state: State, low: float, high: float, spread: float) -> bool:
    if state.position is None and any(o.kind == "market" for o in state.orders):
        return True
    return any(low <= level + EPS if down else high >= level - EPS for level, down, _, _ in _triggers(state, spread))


def fill_entry(state: State, o: EntryOrder, bid: float, ts: int, *, gap: bool, spread: float, slip: float) -> Fill:
    if o.kind == "limit":
        slip = 0.0
        price = o.level + (spread if o.on_chart and o.side > 0 else 0.0)
    else:
        price = bid + spread + slip if o.side > 0 else bid - slip
    stops = []
    if o.stop_distance is not None:
        stops.append((price - o.side * o.stop_distance, o.meta.get("distance_tag", "stop")))
    if o.stop_level is not None:
        stops.append((o.stop_level, o.meta.get("level_tag", "stop")))
    stop, stop_tag = (max(stops) if o.side > 0 else min(stops)) if stops else (None, "stop")
    target = o.target_level
    if target is None and o.target_distance is not None:
        target = price + o.side * o.target_distance
    state.position = Position(o.symbol, o.side, o.lots, price, ts, stop, stop_tag, target, dict(o.meta))
    state.orders = []
    f = Fill("entry", o.side, o.lots, price, bid, ts, o.tag, gap, slip, spread, order=o)
    state.fills.append(f)
    return f


def fill_exit(state: State, bid: float, ts: int, tag: str, *, gap: bool, spread: float, slip: float) -> Fill:
    pos = state.position
    if tag == "target" and pos.target is not None:
        slip, price = 0.0, pos.target
    else:
        price = bid - slip if pos.side > 0 else bid + spread + slip
    f = Fill("exit", -pos.side, pos.lots, price, bid, ts, tag, gap, slip, spread)
    state.position = None
    state.orders = []
    state.fills.append(f)
    return f


def _hit(state: State, trig, bid: float, ts: int, gap: bool, spread: float, slip: float) -> None:
    _, _, tag, order = trig
    if order is None:
        fill_exit(state, bid, ts, tag, gap=gap, spread=spread, slip=slip)
    else:
        fill_entry(state, order, bid, ts, gap=gap, spread=spread, slip=slip)


def _arrive(state: State, p: float, ts: int, spread: float, slip: float) -> None:
    if state.position is None:
        market = next((o for o in state.orders if o.kind == "market"), None)
        if market is not None:
            fill_entry(state, market, p, ts, gap=False, spread=spread, slip=slip)
    for _ in range(4):
        hit = next((t for t in _triggers(state, spread) if (p <= t[0] + EPS if t[1] else p >= t[0] - EPS)), None)
        if hit is None:
            return
        _hit(state, hit, p, ts, abs(p - hit[0]) > EPS, spread, slip)


def _move(state: State, a: float, b: float, ts: int, spread: float, slip: float) -> None:
    down, pos = b < a, a
    for _ in range(8):
        best = None
        for t in _triggers(state, spread):
            level = t[0]
            if t[1] != down or not (b - EPS <= level <= pos + EPS if down else pos - EPS <= level <= b + EPS):
                continue
            if best is None or (level > best[0] if down else level < best[0]):
                best = t
        if best is None:
            return
        pos = best[0]
        _hit(state, best, pos, ts, False, spread, slip)


def run_path(state: State, points: list[Point], spread: float, slip: float) -> State:
    prev = None
    for price, jump, ts in points:
        if prev is None or jump:
            _arrive(state, price, ts, spread, slip)
        else:
            _move(state, prev, price, ts, spread, slip)
        prev = price
    return state


def state_value(state: State, close: float) -> float:
    """Cash from the bar's fills plus the open position at the close, in price x lots."""
    cash = -sum(f.side * f.lots * f.price for f in state.fills)
    return cash + (state.position.side * state.position.lots * close if state.position else 0.0)


def signature(state: State) -> tuple:
    return tuple((f.kind, f.tag, round(f.price, 9)) for f in state.fills)


def bar_points(o: float, h: float, low: float, c: float, ts: int, high_first: bool) -> list[Point]:
    mid = [(h, False, ts), (low, False, ts)] if high_first else [(low, False, ts), (h, False, ts)]
    return [(o, True, ts), *mid, (c, False, ts)]


def replay_bar(state: State, o: float, h: float, low: float, c: float, ts: int, *, spread: float, slip: float,
               detail=None) -> tuple[State, dict | None]:
    """Replay one bar. `detail()` returns finer (open, high, low, close, ts) bars covering it, or None.

    Returns the new state and, when the bar was ambiguous, how it was settled."""
    if not may_trigger(state, low, h, spread):
        return state, None
    a = run_path(state.copy(), bar_points(o, h, low, c, ts, True), spread, slip)
    b = run_path(state.copy(), bar_points(o, h, low, c, ts, False), spread, slip)
    if signature(a) == signature(b):
        return a, None
    worst = a if state_value(a, c) <= state_value(b, c) else b
    gap = abs(state_value(a, c) - state_value(b, c))
    fine = detail() if detail is not None else None
    if fine:
        cur = state.copy()
        unresolved = False
        for fo, fh, fl, fc, fts in fine:
            before = len(cur.fills)
            cur, note = replay_bar(cur, fo, fh, fl, fc, fts, spread=spread, slip=slip)
            unresolved |= note is not None
            for f in cur.fills[before:]:
                f.detail = True
        # finer bars from a shorter session can miss the move that triggered the order; then the worse case stands
        if cur.fills:
            return cur, {"settled_by": "finer bars, worse case" if unresolved else "finer bars", "value_gap": gap}
    for f in worst.fills:
        f.ambiguous = True
    return worst, {"settled_by": "worse case", "value_gap": gap}
