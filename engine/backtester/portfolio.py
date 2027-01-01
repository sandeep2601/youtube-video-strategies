"""Several saved reports traded together in one account.

Every strategy runs its own unchanged code and sees its share of the account as its equity. Cash, margin and the
combined limits belong to the whole account, so a loss in one strategy makes the next trade of every other one smaller.

Bars of different lengths share one clock. At every moment the bars that end are finished first (fills, account value,
`on_bar_close`), then the bars that start are opened. A 15-minute bar is therefore booked when it ends, and never
earlier, even while one-minute bars of another strategy pass inside it.
"""

from __future__ import annotations

import os
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, wait
from dataclasses import dataclass, replace
from datetime import date
from typing import Any

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from . import analytics, presets
from .bars import NY, Bars, day_to_iso, iso_to_day
from .data import MARKETS
from .engine import Context, Engine, Instrument, Market, RunResult
from .fills import EntryOrder, Fill, fill_exit, replay_bar
from .service import PropRules, RunConfig, instruments
from .strategies import get_strategy

HOUR = 3_600_000_000_000
MIN_FIT = 0.5  # a trade cut below this share of its size to fit a risk limit is skipped instead


# -------------------------------------------------------------------- settings
class SleeveConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    share_pct: float = Field(gt=0, le=100)


class Limits(BaseModel):
    """Rules for the whole account. Percentages are of its current equity."""

    model_config = ConfigDict(extra="forbid")

    max_open_risk_pct: float | None = Field(None, gt=0, le=100)
    max_class_risk_pct: float | None = Field(None, gt=0, le=100)
    max_open_trades: int | None = Field(None, ge=1, le=100)
    max_per_market: int | None = Field(None, ge=1, le=8)
    daily_stop_pct: float | None = Field(None, gt=0, le=100)

    def any(self) -> bool:
        return any(v is not None for v in self.model_dump().values())


class PortfolioConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field("", max_length=120)
    sleeves: list[SleeveConfig] = Field(min_length=1, max_length=8)
    capital: float = Field(100_000, gt=0, le=1e9)
    start: date | None = None
    end: date | None = None
    broker: str | None = None  # None keeps the costs of every report
    limits: Limits = Field(default_factory=Limits)
    prop_firm: str | None = None
    prop_rules: PropRules | None = None

    @field_validator("sleeves")
    @classmethod
    def _unique(cls, v: list[SleeveConfig]) -> list[SleeveConfig]:
        if len({s.run_id for s in v}) < len(v):
            raise ValueError("Each report can be added once.")
        return v

    @model_validator(mode="after")
    def _check(self) -> PortfolioConfig:
        if self.broker:
            presets.broker(self.broker)
        if self.prop_firm:
            preset = presets.prop_firm(self.prop_firm)
            if self.prop_rules is None:
                self.prop_rules = PropRules(**preset["rules"])
        return self


@dataclass
class Sleeve:
    """One strategy of the portfolio with everything it needs to run."""

    name: str
    cfg: RunConfig
    share: float  # 0 to 1
    bars: dict[str, Bars]
    instruments: dict[str, Instrument]
    detail: dict[str, Bars]
    use_data_spread: bool = False


# -------------------------------------------------------------------- what a strategy sees
class _Window:
    """The engine as one strategy sees it: its own markets and its share of the account."""

    def __init__(self, engine: PortfolioEngine, number: int, share: float, symbols: list[str]):
        self.whole, self.share, self.prefix = engine, share, f"{number}:"
        self.markets = {s: engine.markets[self.prefix + s] for s in symbols}

    @property
    def equity_now(self) -> float:
        return self.whole.equity_now * self.share

    @property
    def high_water(self) -> float:
        return self.whole.high_water * self.share

    @property
    def balance(self) -> float:
        return self.whole.balance * self.share

    def finish_paused(self, symbol: str, reason: str) -> None:
        self.whole.finish_paused(self.prefix + symbol, reason)

    def log(self, event: str, symbol: str, **details: Any) -> None:
        self.whole.log(event, self.prefix + symbol, **details)


class SleeveContext(Context):
    def affordable_lots(self, symbol: str, price: float) -> float:
        whole = Context(self._e.whole)  # free margin is that of the whole account
        return whole.affordable_lots(self._e.prefix + symbol, price)

    def enter(self, order: EntryOrder) -> None:
        m = self._e.markets[order.symbol]
        if self._e.whole.stopped(m):
            if m.trade is not None and m.state.position is None:
                self.finish_trade(order.symbol, "daily_loss_stop")
            return
        m.state.orders.append(replace(order, symbol=self._e.prefix + order.symbol))


class _Router:
    """Passes the engine's events to the strategy that owns the market."""

    def __init__(self, strategies: list[Any]):
        self.strategies = strategies
        self.contexts: list[SleeveContext] = []

    def _to(self, key: str) -> tuple[Any, SleeveContext, str]:
        n, symbol = key.split(":", 1)
        return self.strategies[int(n)], self.contexts[int(n)], symbol

    def start(self, _: Context, keys: list[str]) -> None:
        for strategy, ctx in zip(self.strategies, self.contexts, strict=True):
            strategy.start(ctx, sorted(ctx._e.markets))

    def on_day(self, _: Context, key: str, day: int) -> None:
        strategy, ctx, symbol = self._to(key)
        strategy.on_day(ctx, symbol, day)

    def on_bar_open(self, _: Context, key: str) -> None:
        strategy, ctx, symbol = self._to(key)
        strategy.on_bar_open(ctx, symbol)

    def on_bar_close(self, _: Context, key: str) -> None:
        strategy, ctx, symbol = self._to(key)
        strategy.on_bar_close(ctx, symbol)

    def on_fill(self, _: Context, key: str, fill: Fill) -> None:
        strategy, ctx, symbol = self._to(key)
        strategy.on_fill(ctx, symbol, fill)


def bar_times(b: Bars, first: int) -> tuple[np.ndarray, np.ndarray]:
    """When each bar starts and ends. Daily bars carry midnight as their label and really span the trading day."""
    if b.timeframe == "1d":
        dates = pd.DatetimeIndex(b.day[first:].astype("datetime64[D]").astype("datetime64[ns]"))
        at = lambda hours: np.asarray((dates + pd.Timedelta(hours=hours)).tz_localize(NY).as_unit("ns").asi8)  # noqa: E731
        return at(-7), at(17)
    start = b.ts[first:]
    end = start + b.tf_ns
    if len(start) > 1:
        end[:-1] = np.minimum(end[:-1], start[1:])
    return start, end


# -------------------------------------------------------------------- engine
class PortfolioEngine(Engine):
    """The single-strategy engine with several strategies, a shared clock and limits for the whole account.

    When two trades want the last of a limit at the same moment, the strategy listed first gets it."""

    def __init__(self, sleeves: list[Sleeve], *, capital: float, start_day: int, end_day: int, limits: Limits | None = None,
                 **kw: Any):
        bars, inst, detail = {}, {}, {}
        recorded = any(s.use_data_spread for s in sleeves)
        for n, s in enumerate(sleeves):
            for symbol, b in s.bars.items():
                key = f"{n}:{symbol}"
                # the engine has one switch for recorded spreads; a sleeve that does not use them gets none
                bars[key] = b if s.use_data_spread or not recorded else replace(b, spread=np.zeros(len(b)))
                inst[key] = replace(s.instruments[symbol], symbol=key)
                if symbol in s.detail:
                    detail[key] = s.detail[symbol]
        router = _Router([get_strategy(s.cfg.strategy)(s.cfg.params, s.cfg.timeframe) for s in sleeves])
        super().__init__(router, bars, inst, capital=capital, start_day=start_day, end_day=end_day, detail=detail,
                         use_data_spread=recorded, keep_events=False, **kw)
        router.contexts = [SleeveContext(_Window(self, n, s.share, list(s.bars))) for n, s in enumerate(sleeves)]
        self.limits = limits or Limits()
        for key, m in self.markets.items():
            number, m.symbol = key.split(":", 1)
            m.owner, m.kind = int(number), MARKETS[m.symbol].asset_class
        self.booked = [0.0] * len(sleeves)  # closed result, costs and swaps of each strategy
        self.by_sleeve: list[Counter[str]] = [Counter() for _ in sleeves]
        # per trading day: each strategy's total result so far, and the day's highest open risk, margin and open trades
        self.results: list[list[float]] = [[] for _ in sleeves]
        self.peaks: dict[str, list[float]] = {"risk_pct": [], "margin_pct": [], "open": []}
        self.day_base = capital  # equity at the end of the previous trading day
        self.stop_day = -1
        self.forced: set[str] = set()  # markets the daily stop still has to close

    # ---------------------------------------------------------------- clock
    def run(self) -> RunResult:
        self._play()
        self._finish()
        if self.eq["day"]:
            for r, total in zip(self.results, self.booked, strict=True):
                r[-1] = total
        return self._result()

    def _play(self, complete: dict[str, int] | None = None) -> None:
        """Run every bar. With `complete`, bars from that number on have started but not ended yet."""
        keys = sorted(self.markets)
        self.strategy.start(self.ctx, keys)
        parts = []
        for k, key in enumerate(keys):
            m = self.markets[key]
            start, end = bar_times(m.bars, m.first)
            index = np.arange(m.first, len(m.bars))
            n = len(end) if complete is None else max(0, complete[key] - m.first)
            parts += [(end[:n], np.zeros(n, np.int8), np.full(n, k, np.int16), index[:n]),
                      (start, np.ones(len(start), np.int8), np.full(len(start), k, np.int16), index)]
        when, phase, who, index = (np.concatenate([p[i] for p in parts]) for i in range(4))  # phase 0 ends bars, 1 starts them
        order = np.lexsort((who, phase, when))  # at one moment, ending bars come before starting ones
        when, phase, who, index = when[order], phase[order], who[order], index[order]
        edges = np.flatnonzero(np.r_[True, (np.diff(when) != 0) | (np.diff(phase) != 0)]) if len(when) else np.empty(0, np.int64)
        edges = np.r_[edges, len(when)]
        for lo in range(0, len(edges) - 1, 5000):
            if self.should_cancel is not None and self.should_cancel():
                self.cancelled = True
                break
            if self.progress is not None:
                self.progress(lo / len(edges))
            cut = edges[lo:lo + 5001]
            base = int(cut[0])
            span = slice(base, int(cut[-1]))
            names, bar, starts, times = who[span].tolist(), index[span].tolist(), phase[span].tolist(), when[span].tolist()
            marks = (cut - base).tolist()
            for a, b in zip(marks, marks[1:], strict=False):
                active = [keys[k] for k in names[a:b]]
                self.now = times[a]
                if starts[a]:
                    for s, i in zip(active, bar[a:b], strict=True):
                        self.markets[s].i = i
                    for s in active:
                        self._begin_bar(s)
                else:
                    self._end_bars(active)

    def _end_bars(self, active: list[str]) -> None:
        for s in active:
            self._replay(s)
            self._close_at_end(s)
        self._mark(active)
        for s in active:
            self.markets[s].done = self.markets[s].i + 1
        for s in active:
            self.strategy.on_bar_close(self.ctx, s)

    # ---------------------------------------------------------------- limits
    @staticmethod
    def open_risk(m: Market) -> float:
        """What the position loses from its entry if its current stop is hit. A stop at or beyond the entry risks nothing."""
        pos = m.state.position
        if pos is None or pos.stop is None:
            return 0.0
        return max(0.0, pos.side * (m.leg_price - pos.stop)) * pos.lots * m.inst.contract_size

    def stopped(self, m: Market) -> bool:
        return m.current_day <= self.stop_day

    def _replay(self, s: str) -> None:
        m = self.markets[s]
        if m.state.position is None and m.state.orders:
            m.state.fills = []
            price = float(m.bars.open[m.i])
            m.state.orders = [x for x in m.state.orders if self._margin_ok(m, x, price)]
            if m.trade is None:
                self._apply_limits(m)
            elif not m.state.orders:
                self.finish_paused(s, "not_reopened")
        super()._replay(s)

    def _apply_limits(self, m: Market) -> None:
        """Ask for permission at the moment an order would fill: try the bar on a copy, then cut or drop the order."""
        lim = self.limits
        if not (lim.max_open_risk_pct or lim.max_class_risk_pct or lim.max_open_trades or lim.max_per_market):
            return
        b, i = m.bars, m.i
        detail = (lambda: self._detail(m)) if m.detail is not None else None
        while m.state.orders:
            trial, _ = replay_bar(m.state.copy(), float(b.open[i]), float(b.high[i]), float(b.low[i]), float(b.close[i]),
                                  int(b.ts[i]), spread=m.spread_at(i, self.use_data_spread), slip=m.slip_at(i), detail=detail)
            fill = next((f for f in trial.fills if f.kind == "entry"), None)
            if fill is None:
                return
            reason, lots = self._decide(m, fill)
            order = fill.order
            if lots > 0:
                if lots < order.lots:
                    self.log(f"CUT_{reason}", m.inst.symbol)
                    order.lots = lots
                return
            self.log(f"REFUSED_{reason}", m.inst.symbol)
            m.state.orders = [x for x in m.state.orders if x is not order]

    def _decide(self, m: Market, fill: Fill) -> tuple[str, float]:
        """(limit that decided, lots allowed)."""
        lim = self.limits
        held = [x for x in self.markets.values() if x.state.position is not None]
        if lim.max_open_trades is not None and len(held) >= lim.max_open_trades:
            return "TRADES", 0.0
        if lim.max_per_market is not None and sum(x.symbol == m.symbol for x in held) >= lim.max_per_market:
            return "MARKET", 0.0
        stop = self._planned_stop(fill)
        risk = abs(fill.price - stop) * fill.lots * m.inst.contract_size if stop is not None else 0.0
        reason, room = "", float("inf")
        for name, pct, group in (("RISK", lim.max_open_risk_pct, held),
                                 ("CLASS", lim.max_class_risk_pct, [x for x in held if x.kind == m.kind])):
            if pct is not None:
                left = self.equity_now * pct / 100 - sum(self.open_risk(x) for x in group)
                if left < room:
                    reason, room = name, left
        if risk <= max(0.0, room) * (1 + 1e-9):  # without a stop the risk is unknown and passes as zero
            return reason, fill.lots
        lots = m.inst.round_lots(fill.lots * max(0.0, room) / risk)
        return reason, lots if lots >= fill.lots * MIN_FIT else 0.0

    def _begin_bar(self, s: str) -> None:
        m = self.markets[s]
        if s in self.forced:
            self.forced.discard(s)
            if m.state.position is not None:
                day = int(m.bars.day[m.i])
                if day != m.current_day:
                    self._charge_swap(m, day - m.current_day)
                m.done = m.i
                m.state.fills = []
                fill = fill_exit(m.state, float(m.bars.open[m.i]), int(m.bars.ts[m.i]), "daily_loss_stop", gap=False,
                                 spread=m.spread_at(m.i, self.use_data_spread), slip=m.slip_at(m.i))
                self._commit(m)
                self.strategy.on_fill(self.ctx, s, fill)
        super()._begin_bar(s)

    # ---------------------------------------------------------------- money
    def _commit(self, m: Market, keep_open: bool = False) -> None:
        before = self.balance
        super()._commit(m, keep_open)
        self.booked[m.owner] += self.balance - before

    def _charge_swap(self, m: Market, nights: int) -> None:
        before = self.balance
        super()._charge_swap(m, nights)
        self.booked[m.owner] += self.balance - before

    def _mark(self, active: list[str]) -> None:
        before, days = self.equity_now, len(self.eq["day"])
        if days and before == self.balance and not self.eq["open_positions"][-1] and not self.closed_now and \
                all(m.state.position is None for m in self.markets.values()) and \
                max(int(m.bars.day[m.i]) for m in map(self.markets.__getitem__, active)) <= self.eq["day"][-1]:
            for s in active:  # nothing is open and nothing was closed, so the account has not moved
                m = self.markets[s]
                m.mark = float(m.bars.close[m.i])
            return
        super()._mark(active)
        totals, risk, held = list(self.booked), 0.0, 0
        for m in self.markets.values():
            if m.state.position is not None:
                held += 1
                totals[m.owner] += self.open_now[m.trade.id][0]
                risk += self.open_risk(m)
        pct = 100 / self.equity_now if self.equity_now > 0 else 0.0
        now = {"risk_pct": risk * pct, "margin_pct": self.margin_now * pct, "open": held}
        if len(self.eq["day"]) > days:
            self.day_base = before
            for r, v in zip(self.results, totals, strict=True):
                r.append(v)
            for k, v in now.items():
                self.peaks[k].append(v)
        else:
            for r, v in zip(self.results, totals, strict=True):
                r[-1] = v
            for k, v in now.items():
                self.peaks[k][-1] = max(self.peaks[k][-1], v)
        limit, day = self.limits.daily_stop_pct, self.eq["day"][-1]
        if limit is not None and self.stop_day < day and self.equity_now <= self.day_base * (1 - limit / 100):
            self.stop_day = day
            self.stats["daily_stops"] += 1
            for s, m in self.markets.items():
                m.state.orders = []
                if m.state.position is not None:
                    self.forced.add(s)

    def log(self, event: str, symbol: str, **details: Any) -> None:
        super().log(event, symbol, **details)
        if symbol:
            self.by_sleeve[int(symbol.split(":", 1)[0])][event] += 1


# -------------------------------------------------------------------- report
def make_sleeves(cfg: PortfolioConfig, loaded: list[tuple[dict[str, Any], RunConfig, dict[str, Bars], dict[str, Bars]]]) -> list[Sleeve]:
    """`loaded` holds, per sleeve: its saved report, configuration, saved bars and finer bars."""
    out = []
    for s, (report, run, bars, detail) in zip(cfg.sleeves, loaded, strict=True):
        known = {k: {x: v for x, v in i.items() if x in Instrument.__dataclass_fields__} for k, i in report["instruments"].items()}
        inst = {k: Instrument(**known[k]) for k in run.markets}
        if cfg.broker:
            fresh = instruments(run.model_copy(update={"broker": cfg.broker, "costs": {}}), bars)
            inst = {k: replace(v, ref_price=inst[k].ref_price) for k, v in fresh.items()}
        out.append(Sleeve(report["name"], run, s.share_pct / 100, {k: bars[k] for k in run.markets}, inst, detail,
                          run.use_data_spread and run.source == "mt5" and not cfg.broker))
    return out


def shared_dates(cfg: PortfolioConfig, runs: list[RunConfig]) -> tuple[int, int]:
    first, last = max(r.start for r in runs), min(r.end for r in runs)
    start, end = cfg.start or first, cfg.end or last
    if first >= last:
        raise ValueError("These reports have no dates in common.")
    if start < first or end > last:
        raise ValueError(f"The reports only share {first} to {last}.")
    if end <= start:
        raise ValueError("The end date must be after the start date.")
    return iso_to_day(start.isoformat()), iso_to_day(end.isoformat())


def weekly_returns(days: list[int], results: list[list[float]], equity: list[float], capital: float) -> np.ndarray:
    """Each strategy's result per week (rows), as a share of the account at the start of that week."""
    d = np.asarray(days, dtype=np.int64)
    week = (d + 3) // 7
    last = np.flatnonzero(np.r_[week[1:] != week[:-1], True])
    totals = np.asarray(results, dtype=float)[:, last]
    base = np.r_[capital, np.asarray(equity, dtype=float)[last][:-1]]
    return np.diff(np.c_[np.zeros(len(results)), totals], axis=1).T / np.where(base > 0, base, np.nan)[:, None]


def correlation(weekly: np.ndarray) -> dict[str, Any] | None:
    """Weekly results, because most strategies have days without a trade and those days hide what moves together."""
    weekly = weekly[np.isfinite(weekly).all(axis=1)]
    n, k = weekly.shape
    if n < 20 or k < 2:
        return None
    moving = weekly.std(axis=0) > 0
    matrix = [[1.0 if a == b else float(np.corrcoef(weekly[:, a], weekly[:, b])[0, 1]) if moving[a] and moving[b] else None
               for b in range(k)] for a in range(k)]
    pairs = [matrix[a][b] for a in range(k) for b in range(a) if matrix[a][b] is not None]
    return {"weeks": n, "matrix": matrix, "average": float(np.mean(pairs)) if pairs else None, "noise": 2 / n ** 0.5}


def deepest_fall(days: list[int], equity: list[float], results: list[list[float]], capital: float) -> dict[str, Any] | None:
    """The largest fall from a high, and how much of it each strategy caused."""
    e = np.r_[capital, np.asarray(equity, dtype=float)]
    dd = analytics.drawdown(e, capital)
    low = int(dd.argmax())
    if dd[low] <= 0:
        return None
    top = int(e[:low + 1].argmax())
    at = lambda r, i: r[i - 1] if i else 0.0  # noqa: E731
    return {"from": day_to_iso(days[max(top - 1, 0)]), "to": day_to_iso(days[low - 1]), "pct": float(dd[low]),
            "amount": float(e[low] - e[top]), "by": [at(r, low) - at(r, top) for r in results]}


def _brief(result: RunResult, capital: float) -> dict[str, Any]:
    s = {**analytics.equity_stats(result.equity, capital), **analytics.trade_stats(result.trades)}
    return {k: s[k] for k in ("net_profit", "return_pct", "max_drawdown_pct", "sharpe", "profit_factor", "trades", "expectancy_r")}


def _side_run(sleeves: list[Sleeve], capital: float, start: int, end: int) -> tuple[RunResult, list[float]]:
    e = PortfolioEngine(sleeves, capital=capital, start_day=start, end_day=end)
    result = e.run()
    return replace(result, legs=[], equity={k: v for k, v in result.equity.items() if k not in ("open", "moments")}), e.results[0]


def run_portfolio(cfg: PortfolioConfig, loaded: list[tuple[dict[str, Any], RunConfig, dict[str, Bars], dict[str, Bars]]],
                  note: Callable[[float, str], None] = lambda p, m: None,
                  should_cancel: Callable[[], bool] | None = None) -> dict[str, Any] | None:
    sleeves = make_sleeves(cfg, loaded)
    start, end = shared_dates(cfg, [s.cfg for s in sleeves])
    # comparisons: every strategy alone with its share of the money, and everything together without limits
    sides = [([replace(s, share=1.0)], cfg.capital * s.share, start, end) for s in sleeves]
    if cfg.limits.any():
        sides.append((sleeves, cfg.capital, start, end))
    engine = PortfolioEngine(sleeves, capital=cfg.capital, start_day=start, end_day=end, limits=cfg.limits, should_cancel=should_cancel,
                             progress=lambda p: note(0.05 + 0.7 * p, "Running the strategies together"))
    small = sum(len(b) for s in sleeves for b in s.bars.values()) < 100_000  # new processes would take longer than the work
    pool = None if small else ProcessPoolExecutor(max(1, min(3, (os.cpu_count() or 2) - 1)))
    try:
        jobs = [pool.submit(_side_run, *x) for x in sides] if pool else []
        result = engine.run()
        if engine.cancelled:
            return None
        if not engine.eq["day"]:
            raise ValueError("There are no bars between the start and end dates.")
        note(0.75, "Running each strategy alone for comparison")
        while pool and not all(j.done() for j in jobs):
            if should_cancel is not None and should_cancel():
                return None
            wait(jobs, timeout=0.5)
            note(0.75 + 0.15 * sum(j.done() for j in jobs) / len(jobs), "Running each strategy alone for comparison")
        done = [j.result() for j in jobs] if pool else [_side_run(*x) for x in sides]
    finally:
        if pool:
            pool.terminate_workers()
    alone, free = done[:len(sleeves)], done[len(sleeves)][0] if cfg.limits.any() else None

    note(0.92, "Building the report")
    days = engine.eq["day"]
    owner = [int(t.symbol.split(":", 1)[0]) for t in result.trades]
    for t in result.trades:
        t.symbol = t.symbol.split(":", 1)[1]
    axis = pd.Index(days)
    apart = np.full(len(days), cfg.capital, dtype=float)
    for own, curve in alone:
        apart += pd.Series(curve, index=own.equity["day"]).reindex(axis).ffill().fillna(0.0).to_numpy()
    rows = []
    for n, s in enumerate(sleeves):
        own = analytics.trade_stats([t for t, o in zip(result.trades, owner, strict=True) if o == n])
        counts = engine.by_sleeve[n]
        rows.append({
            "run_id": cfg.sleeves[n].run_id, "name": s.name, "strategy": s.cfg.strategy,
            "strategy_name": get_strategy(s.cfg.strategy).name, "timeframe": s.cfg.timeframe, "source": s.cfg.source,
            "broker_name": presets.broker(cfg.broker or s.cfg.broker)["name"], "markets": s.cfg.markets,
            "share_pct": cfg.sleeves[n].share_pct, **own,
            "max_drawdown_pct": float(analytics.drawdown(cfg.capital + np.asarray(engine.results[n]), cfg.capital).max()),
            "refused": sum(v for k, v in counts.items() if k.startswith("REFUSED_")),
            "cut": sum(v for k, v in counts.items() if k.startswith("CUT_")),
            "margin_refused": counts["MARGIN_REJECTED"], "too_small": counts["TOO_SMALL"],
            "alone": _brief(alone[n][0], cfg.capital * s.share), "result": engine.results[n]})
    summary = analytics.summarize(result, cfg.capital)
    loose = [s for n, s in enumerate(sleeves) if any(t.stop is None for t, o in zip(result.trades, owner, strict=True) if o == n)]
    report = {
        "config": {**cfg.model_dump(mode="json"), "start": day_to_iso(start), "end": day_to_iso(end)},
        "summary": summary, "stats": result.stats,
        "equity": {k: result.equity[k] for k in ("day", "equity", "low", "balance")}, "peaks": engine.peaks, "sleeves": rows,
        "separate": {"equity": apart.tolist(), "net_profit": float(apart[-1] - cfg.capital),
                     "max_drawdown_pct": float(analytics.drawdown(apart, cfg.capital).max())},
        "no_limits": {**_brief(free, cfg.capital), "equity": pd.Series(free.equity["equity"], index=free.equity["day"])
                      .reindex(axis).ffill().fillna(cfg.capital).tolist()} if free else None,
        "correlation": correlation(weekly_returns(days, engine.results, result.equity["equity"], cfg.capital)),
        "fall": deepest_fall(days, result.equity["equity"], engine.results, cfg.capital),
        "trades": [{"id": t.id, "sleeve": o, "symbol": t.symbol, "side": t.side, "lots": t.lots, "entry_ts": t.entry_ts,
                    "entry_price": t.entry_price, "exit_ts": t.exit_ts, "exit_price": t.exit_price, "exit_reason": t.exit_reason,
                    "net": t.net, "r": t.r} for t, o in zip(result.trades, owner, strict=True)],
        "warnings": warnings(cfg, sleeves, engine, summary, start, end, loose), "prop": None, "monte_carlo": None}
    rules = cfg.prop_rules.model_dump() if cfg.prop_rules else None
    if rules:
        basis = {s.cfg.params.get("risk_basis", "equity") for s in sleeves}
        report["prop"] = {
            "firm": presets.prop_firm(cfg.prop_firm) if cfg.prop_firm else None, "rules": rules,
            "check": analytics.prop_check(result.equity, rules, cfg.capital),
            # restarting the challenge needs one measure to resize the trades by
            "rolling": analytics.prop_rolling(result.equity, rules, cfg.capital, sized_on=basis.pop()) if len(basis) == 1 else None}
    note(0.95, "Running Monte Carlo")
    if len(days) >= 10 and summary["trades"]:
        report["monte_carlo"] = analytics.monte_carlo(result, cfg.capital, rules=rules)
    return report


def warnings(cfg: PortfolioConfig, sleeves: list[Sleeve], e: PortfolioEngine, summary: dict[str, Any], start: int, end: int,
             loose: list[Sleeve]) -> list[dict[str, str]]:
    out = []
    add = lambda level, text: out.append({"level": level, "text": text})  # noqa: E731
    names = lambda items: ", ".join(f"“{s.name}”" for s in items)  # noqa: E731
    for s in sleeves:
        strategy = get_strategy(s.cfg.strategy)(s.cfg.params, s.cfg.timeframe)
        for level, text in strategy.notes(start, end):
            add(level, f"{s.name}: {text}")
    if (end - start) < 365:
        add("high", f"The reports share only {end - start} days. That is too short to judge how they behave together.")
    if summary["trades"] < 100:
        add("medium", f"{summary['trades']} trades give a rough picture. Several hundred would be more reliable.")
    share = sum(s.share_pct for s in cfg.sleeves)
    if share > 100.001:
        add("medium", f"The shares add up to {share:g}%, so the account risks more than any one strategy’s settings say.")
    if not cfg.broker and len({s.cfg.broker for s in sleeves}) > 1:
        add("medium", "The reports use costs of different brokers, and one account has one broker. Choose a broker to use its costs for all of them.")
    if any(s.cfg.costs for s in sleeves) and not cfg.broker:
        add("info", "At least one report uses edited costs. They are kept here.")
    if loose and (cfg.limits.max_open_risk_pct or cfg.limits.max_class_risk_pct):
        add("high", f"{names(loose)} trades without a stop, so its possible loss is unknown and the open-risk limits do not count it.")
    used = [m for s in sleeves for m in s.cfg.markets]
    both = sorted({m for m in used if used.count(m) > 1})
    if both:
        add("info", f"More than one strategy trades {', '.join(MARKETS[m].name for m in both)}. Opposite positions are held side by side and "
                    "both use margin, as in a hedging account.")
    lengths = {s.cfg.timeframe for s in sleeves}
    if len(lengths) > 1:
        add("info", "Trades of longer bars are booked when the bar ends, so the other strategies and the limits notice them later than they would live.")
    if "1d" in lengths and cfg.limits.daily_stop_pct:
        add("medium", "Daily bars give one price a day, so the daily loss stop can only act on those strategies at the day’s end.")
    if e.stats.get("margin_rejections"):
        add("medium", f"Orders rejected for insufficient margin: {e.stats['margin_rejections']}.")
    if e.stats.get("margin_stop_outs"):
        add("high", f"The broker’s margin stop-out closed positions {e.stats['margin_stop_outs']} times.")
    if e.stats.get("TOO_SMALL"):
        add("medium", f"{e.stats['TOO_SMALL']} trades were skipped because their size was below the broker’s minimum lot. A larger share or account would take them.")
    if summary["final_equity"] <= 0:
        add("high", "The account was wiped out.")
    return out
