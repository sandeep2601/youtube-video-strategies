"""Turn a run configuration into a finished, saved report."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import fields, replace
from datetime import UTC, date, datetime
from typing import Any, Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from . import analytics, presets
from .bars import NY, TF_MINUTES, Bars, Days, day_to_iso, iso_to_day
from .data import MARKETS, SOURCES, YAHOO_LIMITS, BarStore, DataError, quality, yahoo_symbol
from .engine import Engine, Instrument, RunResult, trade_rows
from .runs import RunStore
from .strategies import get_strategy

FINER = {"yahoo": {"1d": "1h", "1h": "5m", "30m": "5m", "15m": "5m"},
         "mt5": {"1d": "1h", "1h": "1m", "30m": "1m", "15m": "1m", "5m": "1m"}}


class CostOverride(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_size: float | None = Field(None, gt=0)
    min_lot: float | None = Field(None, gt=0)
    lot_step: float | None = Field(None, gt=0)
    tick_size: float | None = Field(None, gt=0)
    spread: float | None = Field(None, ge=0)
    commission_per_lot_side: float | None = Field(None, ge=0)
    swap_long_pct: float | None = Field(None, ge=-200, le=200)
    swap_short_pct: float | None = Field(None, ge=-200, le=200)
    slippage: float | None = Field(None, ge=0)
    leverage: float | None = Field(None, ge=1, le=5000)


class PropRules(BaseModel):
    model_config = ConfigDict(extra="ignore")

    profit_target_pct: float | None = Field(None, gt=0, le=1000)
    daily_loss_pct: float | None = Field(None, gt=0, le=100)
    daily_loss_basis: Literal["start_balance", "max_balance_equity", "initial"] | None = "max_balance_equity"
    daily_loss_action: Literal["fail", "pause"] = "fail"
    max_loss_pct: float | None = Field(None, gt=0, le=100)
    floating_loss_pct: float | None = Field(None, gt=0, le=100)  # open loss of all positions together, of the first balance
    drawdown_type: Literal["static", "trailing_eod", "trailing_intraday"] = "static"
    trail_locks_at_start: bool = False
    consistency_pct: float | None = Field(None, gt=0, le=100)
    min_days: int | None = Field(None, ge=0)
    max_days: int | None = Field(None, ge=1)
    overnight_allowed: bool = True
    weekend_allowed: bool = True
    flat_by: str | None = None


class RunConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field("", max_length=120)
    strategy: str
    params: dict[str, Any] = Field(default_factory=dict)
    source: Literal["yahoo", "mt5"] = "yahoo"
    timeframe: str
    markets: list[str] = Field(min_length=1)
    start: date
    end: date
    capital: float = Field(100_000, gt=0, le=1e9)
    broker: str = "generic"
    costs: dict[str, CostOverride] = Field(default_factory=dict)
    cost_scaling: Literal["price", "fixed"] = "price"
    use_data_spread: bool = False
    prop_firm: str | None = None
    prop_rules: PropRules | None = None

    @field_validator("markets")
    @classmethod
    def _markets(cls, v: list[str]) -> list[str]:
        unknown = [m for m in v if m not in MARKETS]
        if unknown:
            raise ValueError(f"unknown market: {', '.join(unknown)}")
        return sorted(set(v), key=list(MARKETS).index)

    @model_validator(mode="after")
    def _check(self) -> RunConfig:
        if self.end <= self.start:
            raise ValueError("The end date must be after the start date.")
        cls = get_strategy(self.strategy)
        if self.timeframe not in cls.timeframes:
            raise ValueError(f"{cls.name} does not support {self.timeframe} bars.")
        self.params = cls(self.params, self.timeframe).p
        presets.broker(self.broker)
        if self.prop_firm:
            preset = presets.prop_firm(self.prop_firm)
            if self.prop_rules is None:
                self.prop_rules = PropRules(**preset["rules"])
        return self


def instruments(cfg: RunConfig, bars: dict[str, Bars]) -> dict[str, Instrument]:
    known = {f.name for f in fields(Instrument)}
    preset = presets.broker(cfg.broker)["instruments"]
    out = {}
    for s in cfg.markets:
        values = {k: v for k, v in preset[s].items() if k in known}
        if s in cfg.costs:
            values.update(cfg.costs[s].model_dump(exclude_none=True))
        out[s] = Instrument(symbol=s, **values)
        if cfg.cost_scaling == "price":
            out[s] = replace(out[s], ref_price=float(bars[s].close[-1]))
    return out


def load_bars(cfg: RunConfig, store: BarStore, note: Callable[[float, str], None]) -> tuple[dict[str, Bars], dict[str, Bars]]:
    strategy = get_strategy(cfg.strategy)(cfg.params, cfg.timeframe)
    # trading days to calendar days, with room for holidays
    start = iso_to_day(cfg.start.isoformat()) - math.ceil(strategy.warmup_days() * 1.6) - 10
    # costs are quoted at today's prices, so the reference price needs bars up to today
    end = iso_to_day(datetime.now(UTC).date().isoformat())
    bars, detail = {}, {}
    for i, s in enumerate(cfg.markets):
        note(0.4 * i / len(cfg.markets), f"Loading {MARKETS[s].name} {cfg.timeframe} bars")
        bars[s] = store.get(cfg.source, s, cfg.timeframe, start, end)
        fine = FINER[cfg.source].get(cfg.timeframe)
        same = cfg.source == "mt5" or (fine and yahoo_symbol(s, fine) == yahoo_symbol(s, cfg.timeframe))
        if fine and same:
            try:
                detail[s] = store.get(cfg.source, s, fine, start, end)
            except DataError:
                pass  # finer bars are optional: without them ambiguous bars use the worse case
    return bars, detail


def make_engine(cfg: RunConfig, bars: dict[str, Bars], detail: dict[str, Bars], inst: dict[str, Instrument], *,
                params: dict[str, Any] | None = None, start: int | None = None, end: int | None = None,
                capital: float | None = None, **kw: Any) -> Engine:
    strategy = get_strategy(cfg.strategy)(params or cfg.params, cfg.timeframe)
    return Engine(strategy, bars, inst, capital=capital or cfg.capital,
                  start_day=start if start is not None else iso_to_day(cfg.start.isoformat()),
                  end_day=end if end is not None else iso_to_day(cfg.end.isoformat()), detail=detail,
                  use_data_spread=cfg.use_data_spread and cfg.source == "mt5", **kw)


def warnings(cfg: RunConfig, bars: dict[str, Bars], result: RunResult, summary: dict[str, Any]) -> list[dict[str, str]]:
    out = []
    add = lambda level, text: out.append({"level": level, "text": text})  # noqa: E731
    strategy = get_strategy(cfg.strategy)(cfg.params, cfg.timeframe)
    start = iso_to_day(cfg.start.isoformat())
    for s, b in bars.items():
        days = Days.from_bars(b).day
        ready = int(days[strategy.warmup_days()]) if len(days) > strategy.warmup_days() else None
        if ready is None:
            add("high", f"{MARKETS[s].name}: too little history for the first signal ({len(days)} days saved, "
                        f"{strategy.warmup_days()} needed). It did not trade.")
        elif ready > start + 7:
            reach = YAHOO_LIMITS[cfg.timeframe][0] if cfg.source == "yahoo" else None
            why = f" Yahoo keeps about {reach + 1} days of {cfg.timeframe} bars." if reach else ""
            add("high", f"{MARKETS[s].name} could only trade from {day_to_iso(ready)}, later than the start date you chose.{why}")
    for level, text in strategy.notes(start, iso_to_day(cfg.end.isoformat())):
        add(level, text)
    n = summary["trades"]
    if n < 30:
        add("high", f"Only {n} trades. That is too few to judge the strategy; the result could easily be luck.")
    elif n < 100:
        add("medium", f"{n} trades give a rough picture. Several hundred would be more reliable.")
    missed = result.stats.get("TOO_SMALL", 0)
    if missed:
        add("high", f"{missed} trades were skipped because their size was below the broker’s minimum lot. "
                    "A larger account, a larger position setting or a smaller contract would take them.")
    if result.stats.get("SIZE_CUT"):
        add("medium", f"{result.stats['SIZE_CUT']} orders were made smaller than planned because the account’s leverage could not "
                      "carry the full size. Those trades risked less than the setting says.")
    if result.stats.get("margin_rejections"):
        add("medium", f"Orders rejected for insufficient margin: {result.stats['margin_rejections']}.")
        last, end = max((t.exit_day for t in result.trades), default=start), iso_to_day(cfg.end.isoformat())
        if end - last > max(30, (end - start) * 0.1):
            add("high", f"The account became too small to trade after {day_to_iso(last)}, so the later part of the test is empty. "
                        "Risking a share of current equity instead of a fixed amount keeps it trading.")
    if cfg.source == "mt5" and cfg.use_data_spread:
        for s, b in bars.items():
            missing = ~(b.spread[b.day >= start] > 0)
            if missing.mean() > 0.01:
                add("info", f"{MARKETS[s].name}: MT5 has no recorded spread for {100 * missing.mean():.0f}% of the bars. The spread "
                            "from the cost table is used there.")
    if result.stats.get("margin_stop_outs"):
        add("high", f"The broker’s margin stop-out closed positions {result.stats['margin_stop_outs']} times.")
    if summary["final_equity"] <= 0:
        add("high", "The account was wiped out.")
    unsettled = result.stats.get("ambiguous_bars", 0) - result.stats.get("settled_by_detail", 0)
    if unsettled:
        add("info", f"On {unsettled} bars the order of the high and low was unknown and mattered. The worse outcome was used.")
    if cfg.source == "yahoo" and {"XAUUSD", "XAGUSD", "USOIL"} & set(cfg.markets):
        add("medium", "Gold, silver and crude oil use Yahoo’s front futures contract, which jumps when it rolls to the next month. "
                      "Those jumps count as profit or loss here. MT5 spot data avoids this.")
    if cfg.source == "yahoo" and cfg.timeframe == "1d" and {"US500", "USTEC"} & set(cfg.markets):
        add("info", "Index levels use regular-hours highs and lows. A CFD that trades overnight can trigger on different days.")
    return out


def run_backtest(cfg: RunConfig, bar_store: BarStore, run_store: RunStore,
                 note: Callable[[float, str], None] = lambda p, m: None,
                 should_cancel: Callable[[], bool] | None = None) -> str | None:
    bars, detail = load_bars(cfg, bar_store, note)
    inst = instruments(cfg, bars)
    note(0.45, "Running the backtest")
    engine = make_engine(cfg, bars, detail, inst, progress=lambda p: note(0.45 + 0.45 * p, "Running the backtest"),
                         should_cancel=should_cancel)
    result = engine.run()
    if engine.cancelled:
        return None
    if not result.equity["day"]:
        raise DataError("There are no bars between the start and end dates.")
    note(0.92, "Building the report")
    summary = analytics.summarize(result, cfg.capital)
    start_day = iso_to_day(cfg.start.isoformat())
    shown = {s: b.until_day(iso_to_day(cfg.end.isoformat())) for s, b in bars.items()}
    report = {
        "config": cfg.model_dump(mode="json"), "summary": summary, "stats": result.stats,
        "warnings": warnings(cfg, shown, result, summary), "equity": {k: v for k, v in result.equity.items() if k not in ("open", "moments")},
        "benchmark": analytics.buy_and_hold(shown, result.equity["day"], cfg.capital, start_day),
        "trades": trade_rows(result.trades), "legs": result.legs,
        "events": [e for e in result.events if e["event"] not in ("ENTRY", "EXIT")][-2000:],
        "instruments": {s: vars(i) for s, i in inst.items()}, "data": [quality(b) for b in shown.values()],
        "source_name": SOURCES[cfg.source], "strategy": get_strategy(cfg.strategy).schema(),
    }
    if cfg.prop_rules is not None:
        rules = cfg.prop_rules.model_dump()
        firm = presets.prop_firm(cfg.prop_firm) if cfg.prop_firm else None
        report["prop"] = {"firm": firm, "rules": rules, "check": analytics.prop_check(result.equity, rules, cfg.capital),
                          "rolling": analytics.prop_rolling(result.equity, rules, cfg.capital,
                                                            sized_on=engine.strategy.p.get("risk_basis", "equity"))}
    return run_store.save(cfg.model_dump(mode="json"), report, shown)


def saved_result(report: dict[str, Any]) -> RunResult:
    """Rebuild the engine's result from a saved report, for Monte Carlo and exports."""
    from .engine import Trade

    names = {f.name for f in fields(Trade)}
    trades = [Trade(**{k: v for k, v in t.items() if k in names}) for t in report["trades"]]
    return RunResult(trades, report["legs"], report["equity"], report["events"], report["stats"])


def trade_chart(run_store: RunStore, run_id: str, trade_id: int, around: int = 150) -> dict[str, Any]:
    """The run's own bars around one trade. Long intraday tests are otherwise drawn with daily bars."""
    report = run_store.load(run_id)
    cfg = RunConfig(**report["config"])
    trade = next((t for t in report["trades"] if t["id"] == trade_id), None)
    if trade is None:
        raise ValueError(f"Trade {trade_id} is not part of this run.")
    b = run_store.load_bars(run_id, trade["symbol"], cfg.timeframe)
    lo = max(0, int(np.searchsorted(b.ts, trade["entry_ts"], "right")) - 1 - around)
    hi = min(len(b), max(int(np.searchsorted(b.ts, trade["exit_ts"], "right")) + around, lo + 1), lo + 6000)
    # levels need the whole trading day before the window
    first = int(np.searchsorted(b.day, b.day[lo], "left"))
    strategy = get_strategy(cfg.strategy)(cfg.params, cfg.timeframe)
    lines = strategy.trade_lines(b.slice(0, hi), trade)
    if lines is None:
        lines = strategy.bar_lines(b.slice(first, hi))
    else:
        first = 0
    times = (b.ts[lo:hi] // 1_000_000_000).tolist()
    if cfg.timeframe != "1d":
        times = _new_york(times)
    shown = []
    for t in report["trades"]:
        if t["symbol"] == trade["symbol"] and b.ts[lo] <= t["entry_ts"] <= b.ts[hi - 1]:
            at = [min(hi - lo - 1, int(np.searchsorted(b.ts[lo:hi], t[k], "right")) - 1) for k in ("entry_ts", "exit_ts")]
            shown.append(_mark(t, times[at[0]], times[at[1]]))
    ohlc = zip(times, *(getattr(b, k)[lo:hi].tolist() for k in ("open", "high", "low", "close")), strict=True)
    return {"market": trade["symbol"], "name": MARKETS[trade["symbol"]].name, "timeframe": cfg.timeframe,
            "bars": [list(r) for r in ohlc],
            "lines": [{**ln, "values": [_clean(v) for v in ln["values"][lo - first:]]} for ln in lines], "trades": shown}


def _clean(v: float | None) -> float | None:
    return None if v is None or math.isnan(v) else float(v)


def _mark(t: dict[str, Any], entry_time: int, exit_time: int) -> dict[str, Any]:
    return {"id": t["id"], "side": t["side"], "entry_time": entry_time, "exit_time": exit_time,
            "entry_price": t["entry_price"], "exit_price": t["exit_price"], "net": t["net"], "r": t["r"],
            "exit_reason": t["exit_reason"]}


def chart(run_store: RunStore, run_id: str, market: str, max_bars: int = 6000) -> dict[str, Any]:
    report = run_store.load(run_id)
    cfg = RunConfig(**report["config"])
    if market not in cfg.markets:
        raise ValueError(f"{market} is not part of this run")
    b = run_store.load_bars(run_id, market, cfg.timeframe)
    days = Days.from_bars(b)
    lines = get_strategy(cfg.strategy)(cfg.params, cfg.timeframe).chart_lines(days)
    lo = max(0, int((b.day < iso_to_day(cfg.start.isoformat())).sum()) - 30)
    timeframe = cfg.timeframe
    first = int(days.day.searchsorted(b.day[lo]))
    if timeframe == "1d" or len(b) - lo > max_bars:
        # too many intraday bars to draw: show trading days instead; fills keep their exact prices
        times = (days.day[first:] * 86_400).tolist()
        o, h, low, c = (getattr(days, k)[first:].tolist() for k in ("open", "high", "low", "close"))
        index = range(first, len(days.day))
        timeframe = "1d"
    else:
        times = (b.ts[lo:] // 1_000_000_000).tolist()
        o, h, low, c = (getattr(b, k)[lo:].tolist() for k in ("open", "high", "low", "close"))
        index = days.day.searchsorted(b.day[lo:]).tolist()
    if timeframe != "1d":
        times = _new_york(times)
    starts = np.asarray(days.day[first:] * 86_400 * 1_000_000_000 if timeframe == "1d" else b.ts[lo:])
    trades = []
    for t in report["trades"]:
        if t["symbol"] != market:
            continue
        if timeframe == "1d":
            at = [int(np.searchsorted(days.day[first:], t[k])) for k in ("entry_day", "exit_day")]
        else:
            at = [int(np.searchsorted(starts, t[k], side="right")) - 1 for k in ("entry_ts", "exit_ts")]
        trades.append(_mark(t, times[max(0, at[0])], times[max(0, at[1])]))
    return {"market": market, "name": MARKETS[market].name, "timeframe": timeframe,
            "bars": [[t, *r] for t, *r in zip(times, o, h, low, c, strict=True)],
            "lines": [{"name": ln["name"], "color": ln["color"], "values": [_clean(ln["values"][i]) for i in index]} for ln in lines],
            "trades": trades}


def _new_york(seconds: list[int]) -> list[int]:
    """Shift bar times so the chart's axis reads New York time. The repeated hour in autumn is nudged forward, because
    the chart needs strictly rising times."""
    local = pd.to_datetime(seconds, unit="s", utc=True).tz_convert(NY).tz_localize(None).as_unit("s").asi8.tolist()
    for i in range(1, len(local)):
        if local[i] <= local[i - 1]:
            local[i] = local[i - 1] + 1
    return local


__all__ = ["TF_MINUTES", "RunConfig", "chart", "run_backtest", "saved_result", "trade_chart"]
