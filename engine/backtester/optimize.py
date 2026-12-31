"""Try many settings on a saved run's data, with the last months kept hidden until the owner opens them.

The search never sees the hidden period: each backtest ends the day before it starts. Opening it is a separate step
that is counted and remembered with the run, because a period that has been looked at no longer tests anything.
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from .bars import iso_to_day
from .service import RunConfig
from .walkforward import OBJECTIVES, _evaluate, _init, add_months, combinations

MAX_COMBINATIONS = 1000
MIN_TRADES = 30  # with fewer trades a setting is shown but cannot be ranked
METRICS = ("return_pct", "cagr_pct", "max_drawdown_pct", "profit_factor", "sharpe", "calmar", "trades", "win_rate_pct",
           "expectancy_r", "final_equity")


class OptimizeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    grid: dict[str, list[float]] = Field(min_length=1)
    objective: Literal["sharpe", "calmar", "cagr_pct", "profit_factor"] = "sharpe"
    hidden_months: int | None = Field(None, ge=1, le=120)


class RevealConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    params: dict[str, float] = Field(min_length=1)


def split(start: date, end: date, hidden_months: int | None) -> tuple[date, int]:
    """First day of the hidden period. By default the last fifth of the run, in whole calendar months."""
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    hidden = hidden_months or max(1, round(months / 5))
    first = add_months(end, 1 - hidden)
    if (first - start).days < 80:
        raise ValueError(f"Hiding {hidden} months leaves less than three months to search. Hide fewer months or use a longer run.")
    return first, hidden


def luck_sharpe(tries: int, years: float) -> float | None:
    """Best yearly Sharpe ratio expected from this many settings that have no edge at all (Bailey and Lopez de Prado's
    expected maximum). It treats the settings as unrelated; neighbours are alike, so the true hurdle is somewhat lower."""
    if tries < 2 or years <= 0:
        return None
    z, g = NormalDist().inv_cdf, 0.5772156649015329
    return math.sqrt(1 / years) * ((1 - g) * z(1 - 1 / tries) + g * z(1 - 1 / (tries * math.e)))


def neighbours(rows: list[dict[str, Any]], axes: dict[str, list[float]], objective: str) -> None:
    """Adds `near`: the average score of the settings one step away. A good result among poor ones is likely luck."""
    at = {tuple(r["params"][k] for k in axes): r for r in rows}
    for key, r in at.items():
        found = []
        for i, values in enumerate(axes.values()):
            j = values.index(key[i])
            for n in (j - 1, j + 1):
                if 0 <= n < len(values):
                    other = at.get((*key[:i], values[n], *key[i + 1:]))
                    if other is not None and other[objective] is not None:
                        found.append(other[objective])
        r["near"] = float(np.mean(found)) if found else None


def _pool(cfg: RunConfig, bars: dict, detail: dict, workers: int | None = None) -> ProcessPoolExecutor:
    return ProcessPoolExecutor(workers or max(1, min(3, (os.cpu_count() or 2) - 1)), initializer=_init,
                               initargs=(cfg.model_dump_json(), bars, detail))


def _day(d: date) -> int:
    return iso_to_day(d.isoformat())


def optimize(cfg: RunConfig, opt: OptimizeConfig, bars: dict, detail: dict, log: dict[str, Any] | None = None, *,
             note: Callable[[float, str], None] = lambda p, m: None, should_cancel: Callable[[], bool] = lambda: False,
             workers: int | None = None) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """Returns the search result and the run's updated log of everything tried so far."""
    hidden_from, hidden = split(cfg.start, cfg.end, opt.hidden_months)
    last = hidden_from - timedelta(days=1)
    combos = combinations(cfg, opt.grid, MAX_COMBINATIONS)
    axes = {k: sorted({p[k] for p in combos}) for k in opt.grid}
    if all(len(v) < 2 for v in axes.values()):
        raise ValueError("Give at least one setting a range with two or more values.")
    todo = combos if cfg.params in combos else [*combos, cfg.params]
    results: dict[int, dict[str, Any]] = {}
    with _pool(cfg, bars, detail, workers) as pool:
        jobs = {pool.submit(_evaluate, p, _day(cfg.start), _day(last), cfg.capital, False): i for i, p in enumerate(todo)}
        for n, fut in enumerate(as_completed(jobs), 1):
            results[jobs[fut]] = fut.result()
            if should_cancel():
                pool.shutdown(cancel_futures=True)
                return None
            note(0.99 * n / len(todo), f"Tried {n} of {len(todo)} settings")
    pick = lambda m: {k: m[k] for k in METRICS}  # noqa: E731
    rows = [{"params": {k: p[k] for k in axes}, **pick(results[i])} for i, p in enumerate(combos)]
    neighbours(rows, axes, opt.objective)
    ranked = sorted((r for r in rows if r["trades"] >= MIN_TRADES and r[opt.objective] is not None),
                    key=lambda r: r[opt.objective], reverse=True)
    old = log or {"tried": [], "reveals": []}
    # the same settings tried again are not a new attempt; the run's own settings were tried before any search
    tried = sorted({*old["tried"], *(json.dumps(p, sort_keys=True) for p in todo)})
    years = ((last - cfg.start).days + 1) / 365.25
    return {
        "objective": opt.objective, "objective_label": OBJECTIVES[opt.objective], "axes": axes, "rows": rows,
        "best": ranked[0]["params"] if ranked else None, "min_trades": MIN_TRADES, "unranked": len(rows) - len(ranked),
        "original": {"params": {k: cfg.params[k] for k in axes}, **pick(results[todo.index(cfg.params)])},
        "search_start": cfg.start.isoformat(), "search_end": last.isoformat(), "search_years": years,
        "hidden_start": hidden_from.isoformat(), "hidden_end": cfg.end.isoformat(), "hidden_months": hidden,
        "combinations": len(rows), "luck_sharpe": luck_sharpe(len(tried), years),
    }, {**old, "tried": tried}


def reveal(cfg: RunConfig, result: dict[str, Any], log: dict[str, Any], chosen: RevealConfig, bars: dict, detail: dict, *,
           workers: int | None = None) -> dict[str, Any]:
    """Trade the hidden period with one searched setting and with the run's own settings. Returns the updated log."""
    if chosen.params not in [r["params"] for r in result["rows"]]:
        raise ValueError("Choose one of the settings from the search.")
    same = [r for r in log["reveals"] if r["params"] == chosen.params and r["hidden_start"] == result["hidden_start"]]
    if same:
        return log
    first, last = (_day(date.fromisoformat(result[k])) for k in ("hidden_start", "hidden_end"))
    params = combinations(cfg, {k: [v] for k, v in chosen.params.items()})[0]
    with _pool(cfg, bars, detail, workers) as pool:
        jobs = [pool.submit(_evaluate, p, first, last, cfg.capital, True) for p in (params, cfg.params)]
        new, old = (j.result() for j in jobs)
    part = lambda m: {**{k: m[k] for k in METRICS},  # noqa: E731
                      "curve": {"day": m["curve"]["day"], "equity": [cfg.capital * r for r in m["curve"]["ratio"]]}}
    entry = {"params": chosen.params, "hidden_start": result["hidden_start"], "hidden_end": result["hidden_end"],
             "opened": datetime.now(UTC).isoformat(timespec="seconds"), "tried_before": len(log["tried"]),
             "chosen": part(new), "original": part(old)}
    return {**log, "reveals": [*log["reveals"], entry]}
