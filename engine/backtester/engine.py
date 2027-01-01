"""The event loop: one shared account, any number of markets, bar by bar.

For every bar start time, in order:
  1. a new trading day charges overnight financing on open positions, then calls `on_day`;
  2. `on_bar_open` runs with the completed bars and this bar's opening price only;
  3. resting orders, stops and targets are replayed inside the bar (see fills.py);
  4. `on_bar_close` runs. Orders it places are active from the next bar.
The account is marked to the closing price after every bar, and to the worst price of the bar for drawdown limits.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from .bars import Bars, Days, day_to_iso
from .fills import EntryOrder, Fill, Position, State, fill_exit, replay_bar


@dataclass
class Instrument:
    """Contract terms and costs. Prices and slippage are in price units; swaps are % of notional a year."""

    symbol: str
    contract_size: float = 1.0
    min_lot: float = 0.01
    lot_step: float = 0.01
    tick_size: float = 0.01
    spread: float = 0.0
    commission_per_lot_side: float = 0.0
    swap_long_pct: float = 0.0
    swap_short_pct: float = 0.0
    slippage: float = 0.0
    leverage: float = 20.0
    ref_price: float | None = None  # price at which spread and slippage were quoted; they scale with price from there

    def scale(self, price: float) -> float:
        return price / self.ref_price if self.ref_price else 1.0

    def round_lots(self, lots: float) -> float:
        steps = math.floor(lots / self.lot_step + 1e-9)
        rounded = round(steps * self.lot_step, 8)
        return rounded if rounded >= self.min_lot - 1e-12 else 0.0


@dataclass
class Trade:
    """One idea from first entry to final exit. A position closed for a session break and reopened stays one trade."""

    id: int
    symbol: str
    side: int
    lots: float
    entry_ts: int
    entry_price: float
    entry_day: int
    risk: float  # account currency lost if the first stop fills at its level
    stop: float | None
    equity_at_entry: float
    exit_ts: int = 0
    exit_price: float = 0.0
    exit_day: int = 0
    exit_reason: str = ""
    gross: float = 0.0  # price P&L at chart prices, before spread, slippage, commission and swap
    spread_cost: float = 0.0
    slippage_cost: float = 0.0
    commission: float = 0.0
    swap: float = 0.0  # negative is paid
    net: float = 0.0
    legs: int = 0
    gap: bool = False
    ambiguous: bool = False
    detail: bool = False
    best: float = 0.0  # best and worst open price move in the trade's favour, price units
    worst: float = 0.0
    closed: bool = False
    setup: str = ""  # the strategy's name for the entry

    @property
    def r(self) -> float:
        return self.net / self.risk if self.risk > 0 else float("nan")


@dataclass
class RunResult:
    trades: list[Trade]
    legs: list[dict[str, Any]]
    equity: dict[str, list]  # per trading day: day, equity, low, balance, open_positions
    events: list[dict[str, Any]]
    stats: dict[str, Any]


class Context:
    """What a strategy may see and do. Everything here is limited to information available at the current moment."""

    def __init__(self, engine: Engine):
        self._e = engine

    # -------- information
    @property
    def equity(self) -> float:
        return self._e.equity_now

    @property
    def high_water(self) -> float:
        return self._e.high_water

    @property
    def balance(self) -> float:
        return self._e.balance

    def days(self, symbol: str) -> tuple[Days, int]:
        """The market's trading days and how many are complete. Use values at index < count only."""
        m = self._e.markets[symbol]
        return m.days, m.completed_days

    def bars(self, symbol: str) -> tuple[Bars, int]:
        """All of the market's bars, including those before the test starts, and how many are complete. Use values at
        index < count only."""
        m = self._e.markets[symbol]
        return m.bars, m.done

    def completed_days(self, symbol: str) -> int:
        return self._e.markets[symbol].completed_days

    def _last(self, symbol: str, values: np.ndarray) -> float | None:
        n = self._e.markets[symbol].completed_days
        return float(values[n - 1]) if n > 0 and not math.isnan(values[n - 1]) else None

    def highest(self, symbol: str, n: int) -> float | None:
        return self._last(symbol, self._e.markets[symbol].days.highest(n))

    def lowest(self, symbol: str, n: int) -> float | None:
        return self._last(symbol, self._e.markets[symbol].days.lowest(n))

    def atr(self, symbol: str, n: int) -> float | None:
        return self._last(symbol, self._e.markets[symbol].days.atr(n))

    def position(self, symbol: str) -> Position | None:
        return self._e.markets[symbol].state.position

    def open_price(self, symbol: str) -> float:
        """The opening price of the bar that is starting."""
        m = self._e.markets[symbol]
        return float(m.bars.open[m.i])

    def bar_high(self, symbol: str) -> float:
        """High of the bar that just completed. Call it from `on_bar_close` only."""
        m = self._e.markets[symbol]
        return float(m.bars.high[m.i])

    def bar(self, symbol: str) -> tuple[float, float, float, float]:
        """Open, high, low and close of the bar that just completed. Call it from `on_bar_close` only."""
        b, i = self._e.markets[symbol].bars, self._e.markets[symbol].i
        return float(b.open[i]), float(b.high[i]), float(b.low[i]), float(b.close[i])

    def volume(self, symbol: str) -> float:
        """Volume of the bar that just completed. Call it from `on_bar_close` only."""
        m = self._e.markets[symbol]
        return float(m.bars.volume[m.i])

    def minute(self, symbol: str) -> int:
        m = self._e.markets[symbol]
        return int(m.bars.minute[m.i])

    def is_last_bar_of_day(self, symbol: str) -> bool:
        """Whether trading stops after this bar until the next trading day. Exchanges publish early closes in advance,
        so this looks at the next bar's date and never at its prices. Live trading has no next bar and uses `Market.last`."""
        m = self._e.markets[symbol]
        if m.last is not None:
            return bool(m.last[m.i])
        return m.i + 1 < len(m.bars) and m.bars.day[m.i + 1] != m.bars.day[m.i]

    def instrument(self, symbol: str) -> Instrument:
        return self._e.markets[symbol].inst

    # -------- actions
    def lots_for_risk(self, symbol: str, risk_money: float, stop_distance: float) -> float:
        inst = self.instrument(symbol)
        if stop_distance <= 0:
            return 0.0
        return inst.round_lots(risk_money / (stop_distance * inst.contract_size))

    def affordable_lots(self, symbol: str, price: float) -> float:
        """The largest size the free margin can carry at this price, keeping 5% of it in reserve."""
        inst = self.instrument(symbol)
        free = self._e.equity_now * 0.95 - self._e._margin_used()
        return inst.round_lots(max(0.0, free) * inst.leverage / (price * inst.contract_size))

    def enter(self, order: EntryOrder) -> None:
        self._e.markets[order.symbol].state.orders.append(order)

    def cancel_entries(self, symbol: str) -> None:
        self._e.markets[symbol].state.orders = []

    def move_stop(self, symbol: str, level: float, tag: str) -> None:
        pos = self.position(symbol)
        if pos is not None:
            pos.stop, pos.stop_tag = level, tag

    def close(self, symbol: str, reason: str, *, keep_trade_open: bool = False) -> None:
        """Close at this bar's open (from `on_day` or `on_bar_open`) or the next bar's open (from `on_bar_close`). An order
        entered in the same call is filled after the close, so a position can be reversed at one open."""
        self._e.markets[symbol].close_request = (reason, keep_trade_open)

    def close_at_end(self, symbol: str, reason: str, *, keep_trade_open: bool = False) -> None:
        """Close at this bar's last price if a position is still open then. Call it from `on_bar_open`."""
        self._e.markets[symbol].end_request = (reason, keep_trade_open)

    def finish_trade(self, symbol: str, reason: str) -> None:
        """End a trade that is flat for a session break and will not be reopened."""
        self._e.finish_paused(symbol, reason)

    def log(self, event: str, symbol: str, **details: Any) -> None:
        self._e.log(event, symbol, **details)


@dataclass
class Market:
    bars: Bars
    inst: Instrument
    days: Days
    detail: Bars | None = None
    i: int = -1
    done: int = 0  # completed bars
    current_day: int = -1
    completed_days: int = 0
    state: State = field(default_factory=lambda: State(None, []))
    trade: Trade | None = None
    close_request: tuple[str, bool] | None = None
    end_request: tuple[str, bool] | None = None
    mark: float = float("nan")
    first: int = 0
    last: np.ndarray | None = None  # live trading: whether each bar is expected to be its day's last

    def spread_at(self, i: int, use_data: bool) -> float:
        s = self.bars.spread[i]
        if use_data and s > 0:  # brokers store 0, not a blank, for bars whose spread was never recorded
            return float(s)
        return self.inst.spread * self.inst.scale(float(self.bars.open[i]))

    def slip_at(self, i: int) -> float:
        return self.inst.slippage * self.inst.scale(float(self.bars.open[i]))


class Engine:
    def __init__(self, strategy: Any, bars: dict[str, Bars], instruments: dict[str, Instrument], *, capital: float,
                 start_day: int, end_day: int, detail: dict[str, Bars] | None = None, use_data_spread: bool = False,
                 stop_out_pct: float = 50.0, progress: Callable[[float], None] | None = None,
                 should_cancel: Callable[[], bool] | None = None, keep_events: bool = True):
        if capital <= 0:
            raise ValueError("starting capital must be above zero")
        self.strategy = strategy
        self.capital = capital
        self.start_day, self.end_day = start_day, end_day
        self.use_data_spread = use_data_spread
        self.stop_out_pct = stop_out_pct
        self.progress, self.should_cancel, self.keep_events = progress, should_cancel, keep_events
        self.markets: dict[str, Market] = {}
        for s, b in bars.items():
            b = b.until_day(end_day)
            self.markets[s] = Market(b, instruments[s], Days.from_bars(b), (detail or {}).get(s),
                                     first=int(np.searchsorted(b.day, start_day, side="left")))
        self.balance = self.equity_now = self.high_water = capital
        self.trades: list[Trade] = []
        self.legs: list[dict[str, Any]] = []
        self.events: list[dict[str, Any]] = []
        self.stats: Counter[str] = Counter()
        self.ambiguity_gap = 0.0
        self.now = 0
        self.eq: dict[str, list] = {"day": [], "equity": [], "low": [], "high": [], "balance": [], "open_positions": [], "open": [], "moments": []}
        # "open" holds, per day, {trade id: [open result at the day's end or None once closed, worst open result]};
        # "moments" holds the same for single bars: the worst bar of the day for every group of trades open together
        self.closed_now: dict[int, float] = {}  # price result of positions closed since the last mark
        self.open_now: dict[int, list[float | None]] = {}  # the last mark's open results and the margin in use
        self.margin_now = 0.0
        self.ctx = Context(self)
        self.cancelled = False

    # ---------------------------------------------------------------- loop
    def run(self) -> RunResult:
        order = sorted(self.markets)
        firsts = [m.bars.ts[m.first:] for m in self.markets.values()]
        times = np.unique(np.concatenate(firsts)) if firsts else np.empty(0, dtype=np.int64)
        cursor = {s: self.markets[s].first for s in order}
        self.strategy.start(self.ctx, order)
        for k, t in enumerate(times):
            if k % 500 == 0:
                if self.should_cancel is not None and self.should_cancel():
                    self.cancelled = True
                    break
                if self.progress is not None:
                    self.progress(k / len(times))
            self.now = int(t)
            active = []
            for s in order:
                m, c = self.markets[s], cursor[s]
                if c < len(m.bars) and m.bars.ts[c] == t:
                    m.i = c
                    cursor[s] = c + 1
                    active.append(s)
            for s in active:
                self._begin_bar(s)
            for s in active:
                self._replay(s)
                self._close_at_end(s)
            self._mark(active)
            for s in active:
                self.markets[s].done = self.markets[s].i + 1
            for s in active:
                self.strategy.on_bar_close(self.ctx, s)
        self._finish()
        return self._result()

    def _begin_bar(self, s: str) -> None:
        m = self.markets[s]
        m.done = m.i
        day = int(m.bars.day[m.i])
        if math.isnan(m.mark):
            m.mark = float(m.bars.open[m.i])  # the first bar has no earlier close to value a position at
        if day != m.current_day:
            if m.state.position is not None and m.current_day >= 0:
                self._charge_swap(m, day - m.current_day)
            m.current_day = day
            m.completed_days = m.days.index_before(day)
            self.strategy.on_day(self.ctx, s, day)
        self.strategy.on_bar_open(self.ctx, s)
        if m.close_request is not None:
            reason, keep = m.close_request
            m.close_request = None
            if m.state.position is not None:
                m.state.fills = []
                orders = m.state.orders  # placed for after the close, such as a reversal at the same open
                fill_exit(m.state, float(m.bars.open[m.i]), int(m.bars.ts[m.i]), reason, gap=False,
                          spread=m.spread_at(m.i, self.use_data_spread), slip=m.slip_at(m.i))
                self._commit(m, keep_open=keep)
                m.state.orders = orders

    def _replay(self, s: str) -> None:
        m = self.markets[s]
        if m.state.position is None and not m.state.orders:
            return
        b, i = m.bars, m.i
        o, h, low, c, ts = float(b.open[i]), float(b.high[i]), float(b.low[i]), float(b.close[i]), int(b.ts[i])
        spread = m.spread_at(i, self.use_data_spread)
        if m.state.position is None:
            m.state.orders = [x for x in m.state.orders if self._margin_ok(m, x, o)]
        m.state.fills = []
        had = m.state.position
        detail = (lambda: self._detail(m)) if m.detail is not None else None
        m.state, note = replay_bar(m.state, o, h, low, c, ts, spread=spread, slip=m.slip_at(m.i), detail=detail)
        if note is not None:
            self.stats["ambiguous_bars"] += 1
            self.stats["settled_by_detail"] += note["settled_by"].startswith("finer")
            self.ambiguity_gap += note["value_gap"] * m.inst.contract_size
            self.log("SAME_BAR", s, **note)
        fills = m.state.fills
        if fills:
            self._commit(m)
            for f in fills:
                self.strategy.on_fill(self.ctx, s, f)
        if m.trade is not None and (had or m.state.position):
            side, ref = m.trade.side, m.trade.entry_price
            if not fills or m.state.position is not None:
                m.trade.best = max(m.trade.best, side * ((h if side > 0 else low) - ref))
                m.trade.worst = min(m.trade.worst, side * ((low if side > 0 else h) - ref))

    def _close_at_end(self, s: str) -> None:
        m = self.markets[s]
        request, m.end_request = m.end_request, None
        if request is None or m.state.position is None:
            return
        m.state.fills = []
        fill_exit(m.state, float(m.bars.close[m.i]), int(m.bars.ts[m.i]) + m.bars.tf_ns, request[0], gap=False,
                  spread=m.spread_at(m.i, self.use_data_spread), slip=m.slip_at(m.i))
        fills = m.state.fills
        self._commit(m, keep_open=request[1])
        for f in fills:
            self.strategy.on_fill(self.ctx, s, f)

    def _detail(self, m: Market):
        d, b, i = m.detail, m.bars, m.i
        if m.bars.timeframe == "1d":
            lo, hi = np.searchsorted(d.day, b.day[i], "left"), np.searchsorted(d.day, b.day[i], "right")
        else:
            lo, hi = np.searchsorted(d.ts, b.ts[i], "left"), np.searchsorted(d.ts, b.ts[i] + b.tf_ns, "left")
        if hi <= lo:
            return None
        return [(float(d.open[j]), float(d.high[j]), float(d.low[j]), float(d.close[j]), int(d.ts[j]))
                for j in range(int(lo), int(hi))]

    # ---------------------------------------------------------------- money
    def _margin_used(self) -> float:
        return sum(m.state.position.lots * m.inst.contract_size * m.mark / m.inst.leverage
                   for m in self.markets.values() if m.state.position is not None)

    def _margin_ok(self, m: Market, o: EntryOrder, price: float) -> bool:
        need = o.lots * m.inst.contract_size * (o.level or price) / m.inst.leverage
        if self._margin_used() + need <= self.equity_now:
            return True
        self.stats["margin_rejections"] += 1
        self.log("MARGIN_REJECTED", o.symbol, needed=round(need, 2), equity=round(self.equity_now, 2))
        return False

    def _charge_swap(self, m: Market, nights: int) -> None:
        pos, trade = m.state.position, m.trade
        pct = m.inst.swap_long_pct if pos.side > 0 else m.inst.swap_short_pct
        amount = pos.lots * m.inst.contract_size * m.mark * pct / 100 / 365 * nights
        self.balance += amount
        trade.swap += amount
        trade.net += amount

    def _commit(self, m: Market, keep_open: bool = False) -> None:
        cs = m.inst.contract_size
        for f in m.state.fills:
            fee = m.inst.commission_per_lot_side * f.lots
            slip_cost = f.slippage * f.lots * cs
            spread_cost = f.spread * f.lots * cs if f.side > 0 else 0.0
            if f.kind == "entry":
                self._open_leg(m, f)
            t = m.trade
            # cash moves at fill prices; the open leg carries the entry price
            t.commission += fee
            t.slippage_cost += slip_cost
            t.spread_cost += spread_cost
            t.net -= fee
            self.balance -= fee
            t.gap |= f.gap
            t.ambiguous |= f.ambiguous
            t.detail |= f.detail
            if f.kind == "exit":
                pnl = -f.side * (f.price - m.leg_price) * f.lots * cs
                self.balance += pnl
                t.net += pnl
                self.closed_now[t.id] = min(pnl, self.closed_now.get(t.id, pnl))
                t.exit_ts, t.exit_price, t.exit_reason = f.ts, f.price, f.tag
                t.exit_day = int(m.bars.day[m.i])
                t.gross = t.net + t.commission + t.slippage_cost + t.spread_cost - t.swap
                move = t.side * (f.chart_price - t.entry_price)
                t.best, t.worst = max(t.best, move), min(t.worst, move)
                if not keep_open:
                    t.closed = True
                    m.trade = None
            self.legs.append({"trade_id": t.id, "symbol": t.symbol, "ts": f.ts, "kind": f.kind,
                              "side": "buy" if f.side > 0 else "sell", "lots": f.lots, "price": f.price, "reason": f.tag,
                              "gap": f.gap, "same_bar": f.ambiguous, "slippage": f.slippage, "spread": f.spread})
            self.log("ENTRY" if f.kind == "entry" else "EXIT", t.symbol, trade=t.id, price=round(f.price, 6),
                     lots=f.lots, reason=f.tag, gap=f.gap)

    def _open_leg(self, m: Market, f: Fill) -> None:
        m.leg_price = f.price
        if m.trade is None:
            stop = self._planned_stop(f)
            risk = abs(f.price - stop) * f.lots * m.inst.contract_size if stop is not None else 0.0
            t = Trade(len(self.trades) + 1, m.inst.symbol, f.side, f.lots, f.ts, f.price, int(m.bars.day[m.i]), risk,
                      stop, self.equity_now, setup=f.tag)
            self.trades.append(t)
            m.trade = t
        m.trade.legs += 1

    @staticmethod
    def _planned_stop(f: Fill) -> float | None:
        o, levels = f.order, []
        if o is None:
            return None
        if o.stop_distance is not None:
            levels.append(f.price - o.side * o.stop_distance)
        if o.stop_level is not None:
            levels.append(o.stop_level)
        return (max(levels) if o.side > 0 else min(levels)) if levels else None

    def finish_paused(self, symbol: str, reason: str) -> None:
        m = self.markets[symbol]
        if m.trade is not None and m.state.position is None:
            m.trade.closed, m.trade.exit_reason = True, reason
            m.trade = None

    def _open_pnl(self, m: Market, price: float) -> float:
        pos = m.state.position
        ask = m.spread_at(m.i, self.use_data_spread) if pos.side < 0 else 0.0
        return pos.side * (price + ask - m.leg_price) * pos.lots * m.inst.contract_size

    def _mark(self, active: list[str]) -> None:
        for s in active:
            m = self.markets[s]
            m.mark = float(m.bars.close[m.i])
        equity = low = high = self.balance
        n_open = 0
        open_now: dict[int, list[float | None]] = {k: [None, v] for k, v in self.closed_now.items()}
        self.closed_now = {}
        for s, m in self.markets.items():
            if m.state.position is None:
                continue
            n_open += 1
            close = worst = self._open_pnl(m, m.mark)
            equity += close
            if s in active:
                b, i = m.bars, m.i
                lo, hi = (b.low[i], b.high[i]) if m.state.position.side > 0 else (b.high[i], b.low[i])
                pos = m.state.position
                if pos.entry_ts >= b.ts[i] and pos.stop is not None:
                    # entered inside this bar: prices before the entry do not count, and the stop bounds the loss
                    lo = max(lo, pos.stop) if pos.side > 0 else min(lo, pos.stop)
                worst = min(close, self._open_pnl(m, float(lo)))
                low += self._open_pnl(m, float(lo))
                high += self._open_pnl(m, float(hi))
            else:
                low += close
                high += close
            earlier = open_now.get(m.trade.id)
            open_now[m.trade.id] = [close, min(worst, earlier[1]) if earlier else worst]
        low = min(low, equity)
        self.equity_now = equity
        self.high_water = max(self.high_water, equity)
        day = max(int(self.markets[s].bars.day[self.markets[s].i]) for s in active)
        q = self.eq
        moment = {k: [end, min(worst, end) if end is not None else worst] for k, (end, worst) in open_now.items()}
        if q["day"] and q["day"][-1] >= day:
            q["equity"][-1], q["balance"][-1], q["open_positions"][-1] = equity, self.balance, n_open
            q["low"][-1], q["high"][-1] = min(q["low"][-1], low), max(q["high"][-1], high, equity)
            for k, (end, worst) in open_now.items():
                q["open"][-1][k] = [end, min(worst, q["open"][-1].get(k, (None, worst))[1])]
        else:
            for key, v in (("day", day), ("equity", equity), ("low", low), ("high", max(high, equity)),
                           ("balance", self.balance), ("open_positions", n_open), ("open", open_now), ("moments", {})):
                q[key].append(v)
        if moment:
            group, worst_of = tuple((k, v[0] is None) for k, v in moment.items()), q["moments"][-1]
            if group not in worst_of or sum(v[1] for v in moment.values()) < sum(v[1] for v in worst_of[group].values()):
                worst_of[group] = moment
        self.open_now, self.margin_now = open_now, 0.0
        if n_open:
            used = self.margin_now = self._margin_used()
            if used > 0 and equity < used * self.stop_out_pct / 100:
                self.stats["margin_stop_outs"] += 1
                self.log("MARGIN_STOP_OUT", "", equity=round(equity, 2), margin=round(used, 2))
                for m in self.markets.values():
                    if m.state.position is not None:
                        m.close_request = ("margin_stop_out", False)

    def _finish(self) -> None:
        """Close whatever is open at the last price, so the final equity is fully realised."""
        for s, m in self.markets.items():
            if m.state.position is not None:
                m.state.fills = []
                fill_exit(m.state, m.mark, int(m.bars.ts[m.i]), "end_of_test", gap=False,
                          spread=m.spread_at(m.i, self.use_data_spread), slip=m.slip_at(m.i))
                self._commit(m)
            elif m.trade is not None:
                self.finish_paused(s, "end_of_test")
        self.equity_now = self.balance
        if self.eq["day"]:
            self.eq["equity"][-1] = self.eq["balance"][-1] = self.balance
            self.eq["open_positions"][-1] = 0
            self.eq["low"][-1] = min(self.eq["low"][-1], self.balance)
            last = self.eq["open"][-1]
            for k, pnl in self.closed_now.items():
                last[k] = [None, min(pnl, last.get(k, (None, pnl))[1])]
                self.eq["moments"][-1][((k, True),)] = {k: [None, pnl]}

    def log(self, event: str, symbol: str, **details: Any) -> None:
        self.stats[event] += 1
        if self.keep_events:
            self.events.append({"ts": self.now, "event": event, "symbol": symbol, **details})

    def _result(self) -> RunResult:
        stats = dict(self.stats)
        stats.update(final_equity=self.balance, capital=self.capital, ambiguity_gap=self.ambiguity_gap,
                     cancelled=self.cancelled, start=day_to_iso(self.start_day), end=day_to_iso(self.end_day))
        return RunResult(self.trades, self.legs, self.eq, self.events, stats)


def trade_rows(trades: list[Trade]) -> list[dict[str, Any]]:
    return [{**asdict(t), "r": t.r} for t in trades]
