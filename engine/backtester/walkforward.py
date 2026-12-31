"""Walk-forward test: tune on one window, trade the next with the chosen settings, and join only the unseen parts.

Fold windows follow the calendar-month scheme of the owner's IndianMarketBacktestEngine.
"""

from __future__ import annotations

import itertools
import math
import os
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from . import analytics
from .bars import day_to_iso, iso_to_day
from .service import RunConfig, instruments, make_engine
from .strategies import get_strategy

OBJECTIVES = {"sharpe": "Sharpe ratio", "calmar": "Return ÷ drawdown", "cagr_pct": "Annual return", "profit_factor": "Profit factor"}
MIN_TRADES = 10  # a window with fewer trades cannot rank settings
MAX_COMBINATIONS = 300


class WalkForwardConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    grid: dict[str, list[Any]] = Field(default_factory=dict)
    in_months: int | None = Field(None, ge=1, le=120)
    out_months: int | None = Field(None, ge=1, le=60)
    anchored: bool = False
    objective: Literal["sharpe", "calmar", "cagr_pct", "profit_factor"] = "sharpe"


def add_months(d: date, months: int) -> date:
    y, m = divmod(d.month - 1 + months, 12)
    return date(d.year + y, m + 1, 1)


def default_windows(start: date, end: date) -> tuple[int, int]:
    years = (end - start).days / 365.25
    return (36, 12) if years >= 7 else (24, 6) if years >= 4 else (12, 3) if years >= 1.4 else (3, 1)


def make_folds(start: date, end: date, in_months: int, out_months: int, anchored: bool) -> list[tuple[date, date, date, date]]:
    """(in-sample start, in-sample end, unseen start, unseen end), ends inclusive."""
    origin = date(start.year, start.month, 1)
    one = lambda d: date.fromordinal(d.toordinal() - 1)  # noqa: E731
    folds, k = [], 0
    while True:
        is_from = origin if anchored else add_months(origin, k * out_months)
        is_to = add_months(origin, in_months + k * out_months)
        oos_to = add_months(is_to, out_months)
        if is_to >= end:
            return folds
        # a final window under half its length says too little to count as a fold
        if (min(oos_to, end) - is_to).days >= (oos_to - is_to).days / 2:
            folds.append((max(is_from, start), one(is_to), is_to, min(one(oos_to), end)))
        k += 1


def combinations(cfg: RunConfig, grid: dict[str, list[Any]], limit: int = MAX_COMBINATIONS) -> list[dict[str, Any]]:
    cls = get_strategy(cfg.strategy)
    grid = grid or {p.key: list(p.grid) for p in cls.params if p.grid}
    unknown = set(grid) - {p.key for p in cls.params}
    if unknown:
        raise ValueError(f"unknown setting: {', '.join(sorted(unknown))}")
    if not grid or not all(grid.values()):
        raise ValueError("Choose at least one value for every tuned setting.")
    if math.prod(len(v) for v in grid.values()) > limit:
        raise ValueError(f"That is more than {limit:,} combinations. Remove some values.")
    out = []
    for values in itertools.product(*grid.values()):
        params = cls({**cfg.params, **dict(zip(grid, values, strict=True))}, cfg.timeframe).p
        if params not in out:
            out.append(params)
    return out


# -------------------------------------------------------------------- worker processes
_W: dict[str, Any] = {}


def _init(cfg_json: str, bars: dict, detail: dict) -> None:
    cfg = RunConfig.model_validate_json(cfg_json)
    _W.update(cfg=cfg, bars=bars, detail=detail, inst=instruments(cfg, bars))


def _evaluate(params: dict[str, Any], start: int, end: int, capital: float, keep_curve: bool) -> dict[str, Any]:
    e = make_engine(_W["cfg"], _W["bars"], _W["detail"], _W["inst"], params=params, start=start, end=end, capital=capital,
                    keep_events=False)
    r = e.run()
    s = {**analytics.equity_stats(r.equity, capital), **analytics.trade_stats(r.trades)}
    if s["cagr_pct"] is None and s["years"] > 0:
        s["cagr_pct"] = (max(s["final_equity"] / capital, 1e-9) ** (1 / s["years"]) - 1) * 100
        s["calmar"] = s["cagr_pct"] / s["max_drawdown_pct"] if s["max_drawdown_pct"] > 0 else None
    out = {k: s[k] for k in ("return_pct", "cagr_pct", "max_drawdown_pct", "profit_factor", "sharpe", "calmar", "trades",
                             "win_rate_pct", "expectancy_r", "final_equity", "gross_profit", "gross_loss", "wins")}
    if keep_curve:
        out["curve"] = {"day": r.equity["day"], "ratio": [v / capital for v in r.equity["equity"]]}
    return out


def _score(m: dict[str, Any], objective: str) -> float:
    v = m.get(objective)
    return v if v is not None and m["trades"] >= MIN_TRADES else -math.inf


def walk_forward(cfg: RunConfig, wf: WalkForwardConfig, bars: dict, detail: dict, *,
                 note: Callable[[float, str], None] = lambda p, m: None, should_cancel: Callable[[], bool] = lambda: False,
                 workers: int | None = None) -> dict[str, Any] | None:
    auto = default_windows(cfg.start, cfg.end)
    in_m, out_m = wf.in_months or auto[0], wf.out_months or auto[1]
    folds = make_folds(cfg.start, cfg.end, in_m, out_m, wf.anchored)
    if len(folds) < 2:
        raise ValueError(f"The run is too short for {in_m} months of tuning and {out_m} unseen months. "
                         "Walk-forward needs at least two folds.")
    combos = combinations(cfg, wf.grid)
    day = lambda d: iso_to_day(d.isoformat())  # noqa: E731
    total = len(folds) * len(combos)
    results: dict[tuple[int, int], dict] = {}
    workers = workers or max(1, min(3, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(cfg.model_dump_json(), bars, detail)) as pool:
        jobs = {pool.submit(_evaluate, p, day(f[0]), day(f[1]), cfg.capital, False): (i, j)
                for i, f in enumerate(folds) for j, p in enumerate(combos)}
        for n, fut in enumerate(as_completed(jobs), 1):
            results[jobs[fut]] = fut.result()
            if should_cancel():
                pool.shutdown(cancel_futures=True)
                return None
            note(0.95 * n / total, f"Tuning: {n} of {total} backtests")
        picks = []
        for i in range(len(folds)):
            best = max(range(len(combos)), key=lambda j: _score(results[i, j], wf.objective))
            picks.append(best if _score(results[i, best], wf.objective) > -math.inf else None)
        note(0.96, "Testing the unseen periods")
        chosen = [combos[j] if j is not None else cfg.params for j in picks]
        oos = [pool.submit(_evaluate, chosen[i], day(f[2]), day(f[3]), cfg.capital, True) for i, f in enumerate(folds)]
        base = [pool.submit(_evaluate, cfg.params, day(f[2]), day(f[3]), cfg.capital, True) for f in folds]
        oos, base = [x.result() for x in oos], [x.result() for x in base]
        base_is = [pool.submit(_evaluate, cfg.params, day(f[0]), day(f[1]), cfg.capital, False) for f in folds]
        base_is = [x.result() for x in base_is]

    tuned = list(wf.grid) or [p.key for p in get_strategy(cfg.strategy).params if p.grid]
    rows = []
    for i, f in enumerate(folds):
        ins = results[i, picks[i]] if picks[i] is not None else base_is[i]
        strip = lambda m: {k: v for k, v in m.items() if k != "curve"}  # noqa: E731
        rows.append({"fold": i + 1, "in_start": f[0].isoformat(), "in_end": f[1].isoformat(), "out_start": f[2].isoformat(),
                     "out_end": f[3].isoformat(), "chosen": {k: chosen[i][k] for k in tuned}, "fallback": picks[i] is None,
                     "in": ins, "out": strip(oos[i]), "base_out": strip(base[i])})
    return {"in_months": in_m, "out_months": out_m, "anchored": wf.anchored, "objective": wf.objective,
            "objective_label": OBJECTIVES[wf.objective], "combinations": len(combos), "backtests": total + 3 * len(folds),
            "tuned": tuned, "base_params": {k: cfg.params[k] for k in tuned}, "folds": rows,
            "tuned_curve": _join(oos, cfg.capital), "base_curve": _join(base, cfg.capital),
            "summary": _summary(rows, oos, base, cfg.capital)}


def _join(parts: list[dict], capital: float) -> dict[str, list]:
    days, eq, level = [], [], capital
    for p in parts:
        days += p["curve"]["day"]
        eq += [level * r for r in p["curve"]["ratio"]]
        level = eq[-1] if eq else level
    return {"day": days, "equity": eq}


def _summary(rows: list[dict], oos: list[dict], base: list[dict], capital: float) -> dict[str, Any]:
    def joined(parts: list[dict]) -> dict[str, Any]:
        c = _join(parts, capital)
        s = analytics.equity_stats({**c, "low": c["equity"], "high": c["equity"], "balance": c["equity"],
                                    "open_positions": [0] * len(c["day"])}, capital)
        trades, gp, gl = (sum(p[k] for p in parts) for k in ("trades", "gross_profit", "gross_loss"))
        return {"return_pct": s["return_pct"], "cagr_pct": s["cagr_pct"], "max_drawdown_pct": s["max_drawdown_pct"],
                "sharpe": s["sharpe"], "trades": trades, "profit_factor": gp / gl if gl > 0 else None,
                "win_rate_pct": 100 * sum(p["wins"] for p in parts) / trades if trades else None,
                "profitable_folds": sum(p["return_pct"] > 0 for p in parts)}

    tuned, fixed = joined(oos), joined(base)
    mean = lambda key, side: float(np.mean([r[side][key] or 0.0 for r in rows]))  # noqa: E731
    in_ret, out_ret = mean("cagr_pct", "in"), mean("cagr_pct", "out")
    picks = Counter(tuple(r["chosen"].items()) for r in rows)
    return {"tuned": tuned, "fixed": fixed, "folds": len(rows), "distinct_choices": len(picks),
            "in_annual_pct": in_ret, "out_annual_pct": out_ret, "efficiency_pct": 100 * out_ret / in_ret if in_ret > 0 else None,
            "first_unseen": rows[0]["out_start"], "last_unseen": rows[-1]["out_end"]}


__all__ = ["OBJECTIVES", "WalkForwardConfig", "day_to_iso", "walk_forward"]
