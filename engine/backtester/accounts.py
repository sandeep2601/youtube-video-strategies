"""Prop-firm account methods, simulated from a stream of trade results in R.

Two videos teach how to run accounts instead of how to enter trades: Golden Bullet (size each evaluation trade so that one
win passes) and Revolving Door (stagger funded accounts, take a payout at 3%, drop the weak ones, buy new evaluations).
Every account copies the same trades. Balances are percentages of the starting balance, so 0 is the start and 8 the target.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any, Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .bars import NY

EPS = 1e-9
DAYS = 5  # trading days in a week
Week = Callable[[int], np.ndarray]  # week number -> results in R, shaped (paths, weekday, trade), NaN where there is no trade


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Terms(Strict):
    size: float = Field(100_000, gt=0, le=10_000_000)
    fee: float = Field(550, gt=0, le=100_000)
    targets_pct: list[float] = Field([8.0, 5.0], min_length=1, max_length=3)
    daily_loss_pct: float = Field(5, gt=0, le=100)
    max_loss_pct: float = Field(10, gt=0, le=100)
    min_days: int = Field(5, ge=0, le=60)
    split_pct: float = Field(80, gt=0, le=100)
    first_payout_days: int = Field(21, ge=0, le=120)
    payout_days: int = Field(14, ge=0, le=120)
    payout_cap_pct: float | None = Field(None, gt=0, le=100)
    good_days: int = Field(0, ge=0, le=30)
    good_day_pct: float = Field(0, ge=0, le=20)
    fee_refund: bool = True

    @model_validator(mode="after")
    def _targets(self) -> Terms:
        if any(not 0 < t <= 100 for t in self.targets_pct):
            raise ValueError("Each profit target needs to be above 0% and at most 100%.")
        return self


class Model(Strict):
    """A trader described by three numbers. Each trade is independent of the one before."""

    win_rate_pct: float = Field(25, ge=0, le=100)
    reward: float = Field(3, gt=0, le=50)
    trades_per_week: int = Field(4, ge=1, le=50)
    cost_r: float = Field(0, ge=0, le=2)

    @property
    def expectancy(self) -> float:
        w = self.win_rate_pct / 100
        return w * self.reward - (1 - w) - self.cost_r


class Sizing(Strict):
    kind: Literal["bullet", "fixed"] = "bullet"
    risk_pct: float = Field(4.5, gt=0, le=50)  # fixed: the risk of every trade; bullet: the most one trade may risk
    full_win_r: float | None = Field(None, gt=0, le=1000)  # left empty, `simulate` uses the trader's own winning trade
    wins_to_pass: int = Field(1, ge=1, le=10)

    def risk(self, gap: Any, wins: Any) -> Any:
        """Risk of the next trade in percent: the distance to the target divided by what the remaining wins pay."""
        if self.kind == "fixed":
            return np.full(np.shape(gap), self.risk_pct)
        return np.minimum(self.risk_pct, gap / (self.full_win_r * np.maximum(1, self.wins_to_pass - wins)))


class Plan(Strict):
    accounts: int = Field(5, ge=1, le=20)
    pipeline: int = Field(5, ge=1, le=20)
    stagger: bool = True
    on_weeks: int = Field(4, ge=1, le=52)
    off_weeks: int = Field(1, ge=0, le=52)
    payout_pct: float = Field(3, gt=0, le=50)
    rest_weeks: int = Field(1, ge=0, le=26)
    drop_pct: float | None = Field(5, gt=0, le=100)
    funded_risk_pct: float = Field(1, gt=0, le=20)
    budget: float = Field(5_000, gt=0, le=10_000_000)
    weeks: int = Field(52, ge=4, le=260)


class AccountsConfig(Strict):
    run_id: str | None = None
    model: Model = Model()
    terms: Terms = Terms()
    bullet: Sizing = Sizing()
    plan: Plan = Plan()
    paths: int = Field(10_000, ge=100, le=20_000)
    seed: int = Field(42, ge=0, le=2**31)


# ------------------------------------------------------------------------------------------------------------ trades
def model_weeks(model: Model, paths: int, seed: int) -> Week:
    """Trades spread evenly over the week. Call it with rising week numbers."""
    rng = np.random.default_rng(seed)
    days = [j * DAYS // model.trades_per_week for j in range(model.trades_per_week)]
    slots = [days[:j].count(d) for j, d in enumerate(days)]

    def week(_: int) -> np.ndarray:
        out = np.full((paths, DAYS, max(slots) + 1), np.nan)
        won = rng.random((paths, model.trades_per_week)) * 100 < model.win_rate_pct
        for j, (d, s) in enumerate(zip(days, slots, strict=True)):
            out[:, d, s] = np.where(won[:, j], model.reward, -1.0) - model.cost_r
        return out

    return week


def report_grid(report: dict[str, Any]) -> tuple[np.ndarray, dict[str, Any]]:
    """A saved report's results in R by week, weekday and order, filed under the day each trade closed."""
    trades = sorted((t for t in report["trades"] if t["r"] is not None), key=lambda t: t["exit_ts"])
    if len(trades) < 30 or len(trades) < 0.9 * len(report["trades"]):
        raise ValueError("This report needs at least 30 trades with a stop, because every result here is measured against the risk taken.")
    ts = pd.DatetimeIndex(np.array([t["exit_ts"] for t in trades], dtype="int64"), tz="UTC")
    if report["config"]["timeframe"] != "1d":
        ts = ts.tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)  # the trading day starts at 17:00 New York
    else:
        ts = ts.tz_localize(None)
    day = ts.normalize().as_unit("s").asi8 // 86_400
    # the first and last day of the test count too, so quiet weeks at either end are kept
    day = np.r_[day, report["equity"]["day"][0], report["equity"]["day"][-1]] + 3  # day 0 is now a Monday
    day = np.where(day % 7 > 4, (day // 7 + 1) * 7, day)  # a weekend close counts on Monday
    lo, hi = int(day.min()) // 7, int(day.max()) // 7
    day = day[:-2]
    place: dict[int, int] = {}
    cells = []
    for d, t in zip(day.tolist(), trades, strict=True):
        cells.append((d // 7 - lo, d % 7, place.get(d, 0), t["r"]))
        place[d] = place.get(d, 0) + 1
    grid = np.full((hi - lo + 1, DAYS, max(place.values())), np.nan)
    for w, d, s, r in cells:
        grid[w, d, s] = r
    r = np.array([t["r"] for t in trades])
    wins = r[r > 0]
    return grid, {"trades": len(r), "weeks": len(grid), "expectancy_r": float(r.mean()), "win_rate_pct": float(100 * len(wins) / len(r)),
                  "average_win_r": float(wins.mean()) if len(wins) else None, "trades_per_week": len(r) / len(grid)}


def report_weeks(grid: np.ndarray, paths: int, seed: int, block: int = 8) -> Week:
    """Joins random stretches of `block` weeks, so good and bad periods stay together as they did in the report."""
    rng = np.random.default_rng(seed)
    start = np.zeros(paths, dtype=int)

    def week(w: int) -> np.ndarray:
        nonlocal start
        if w % block == 0:
            start = rng.integers(0, len(grid), paths)
        return grid[(start + w % block) % len(grid)]

    return week


# ------------------------------------------------------------------------------------------------------- evaluations
def _done_for_today(balance: np.ndarray, opened: np.ndarray, risk: Any, terms: Terms) -> np.ndarray:
    """After a losing start, a trade whose loss would reach the daily limit is left alone."""
    return (balance < opened - EPS) & (balance - risk - opened <= -terms.daily_loss_pct + EPS)


class Evaluations:
    """Evaluation accounts, one row per path. A phase ends on the day its target and its minimum days are both met; days
    after the target are assumed to be covered with tiny trades."""

    def __init__(self, shape: tuple[int, int], terms: Terms, sizing: Sizing) -> None:
        self.terms, self.sizing, self.targets = terms, sizing, np.array(terms.targets_pct)
        self.on, self.hit = np.zeros(shape, bool), np.zeros(shape, bool)
        self.balance = np.zeros(shape)
        self.phase, self.wins, self.days, self.trades = (np.zeros(shape, int) for _ in range(4))

    def open(self, mask: np.ndarray) -> None:
        self.on |= mask
        self._reset(mask)
        self.phase[mask] = 0

    def _reset(self, mask: np.ndarray) -> None:
        self.hit[mask] = False
        self.balance[mask] = 0
        self.wins[mask] = 0
        self.days[mask] = 0

    def day(self, results: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """One trading day. Returns the accounts that passed the last phase, failed, and failed on the daily limit."""
        t = self.terms
        opened, daily, failed = self.balance.copy(), np.zeros_like(self.on), np.zeros_like(self.on)
        target = self.targets[self.phase]
        for k in range(results.shape[1]):
            r = results[:, k, None]
            risk = self.sizing.risk(target - self.balance, self.wins)
            go = self.on & ~self.hit & ~np.isnan(r) & ~_done_for_today(self.balance, opened, risk, t)
            if not go.any():
                continue
            self.balance = np.where(go, self.balance + risk * np.nan_to_num(r), self.balance)
            self.trades += go
            self.wins += go & (r > 0)
            over = go & (self.balance <= -t.max_loss_pct + EPS)
            day_over = go & ~over & (self.balance - opened <= -t.daily_loss_pct + EPS)
            daily |= day_over
            failed |= over | day_over
            self.on &= ~(over | day_over)
            self.hit |= go & self.on & (self.balance >= target - EPS)
        self.days += self.on
        done = self.on & self.hit & (self.days >= t.min_days)
        passed = done & (self.phase == len(self.targets) - 1)
        self.on &= ~passed
        move = done & ~passed
        self.phase += move
        self._reset(move)
        return passed, failed, daily


def challenge(week: Week, terms: Terms, sizing: Sizing, paths: int, max_weeks: int = 156) -> dict[str, Any]:
    """Chance, time and cost of one evaluation under one way of sizing."""
    e = Evaluations((paths, 1), terms, sizing)
    e.open(np.ones((paths, 1), bool))
    took = np.zeros(paths, int)
    first_phase, won, lost, by_day = (np.zeros(paths, bool) for _ in range(4))
    for w in range(max_weeks):
        trades = week(w)
        for d in range(DAYS):
            passed, failed, daily = e.day(trades[:, d])
            first_phase |= passed[:, 0] | (e.phase[:, 0] > 0)
            won |= passed[:, 0]
            lost |= failed[:, 0]
            by_day |= daily[:, 0]
            took[passed[:, 0] | failed[:, 0]] = w * DAYS + d + 1
        if not e.on.any():
            break
    share = lambda m: float(100 * m.mean())  # noqa: E731
    return {"phase1_pct": share(first_phase), "pass_pct": share(won), "fail_pct": share(lost), "open_pct": share(~won & ~lost),
            "fail_daily_pct": share(by_day), "margin_pct": float(196 * math.sqrt(won.mean() * (1 - won.mean()) / paths)),
            "median_days": float(np.median(took[won])) if won.any() else None,
            "average_trades": float(e.trades[:, 0].mean()), "fee_per_funded": float(terms.fee / won.mean()) if won.any() else None}


def ladder(terms: Terms, sizing: Sizing, phase: int = 0) -> list[dict[str, Any]]:
    """The trades of a losing start, until the account is gone: what the next trade risks and where a loss leaves it."""
    rows, balance, target = [], 0.0, terms.targets_pct[phase]
    while len(rows) < 12:
        plan = float(sizing.model_copy(update={"risk_pct": math.inf}).risk(target - balance, 0))
        risk = float(sizing.risk(target - balance, 0))
        after = balance - risk
        lost = after <= -terms.max_loss_pct + EPS or risk >= terms.daily_loss_pct - EPS
        rows.append({"trade": len(rows) + 1, "balance": terms.size * (1 + balance / 100), "risk": terms.size * risk / 100, "risk_pct": risk,
                     "limited": plan > risk + EPS, "after_win": terms.size * (1 + (balance + risk * sizing.full_win_r) / 100),
                     "after_loss": terms.size * (1 + after / 100), "fails": bool(lost)})
        if lost:
            break
        balance = after
    return rows


# ---------------------------------------------------------------------------------------------------- funded accounts
def revolve(week: Week, terms: Terms, sizing: Sizing, plan: Plan, paths: int, cancelled: Callable[[], bool] = lambda: False,
            ) -> dict[str, Any] | None:
    """Runs evaluations and funded accounts from one budget. Starts with no funded account and buys at most one evaluation
    a day, while the cash lasts and fewer than `pipeline` are running or waiting."""
    shape = (paths, plan.accounts)
    evals = Evaluations((paths, plan.pipeline), terms, sizing)
    ready = np.zeros(paths, int)
    live, waiting, first = np.zeros(shape, bool), np.zeros(shape, bool), np.zeros(shape, bool)
    balance = np.zeros(shape)
    good, cycle, rest = (np.zeros(shape, int) for _ in range(3))
    cash = np.full(paths, float(plan.budget))
    bought, funded, payouts, lost, dropped = (np.zeros(paths, int) for _ in range(5))
    paid, refunds, lowest = np.zeros(paths), np.zeros(paths), np.zeros(paths)
    curve = np.zeros((plan.weeks + 1, paths))
    slot = np.arange(plan.accounts)
    for w in range(plan.weeks):
        if cancelled():
            return None
        trades = week(w)
        on = (w >= slot) & ((w - slot) % (plan.on_weeks + plan.off_weeks) < plan.on_weeks) if plan.stagger else np.ones(len(slot), bool)
        for d in range(DAYS):
            today, calendar = w * DAYS + d, w * 7 + d
            # passed evaluations become funded accounts where there is room
            fill = ~live & (np.cumsum(~live, axis=1) <= ready[:, None])
            new = fill.sum(axis=1)
            ready -= new
            funded += new
            live |= fill
            first |= fill
            waiting[fill] = False
            balance[fill], good[fill], cycle[fill], rest[fill] = 0, 0, calendar, 0
            buy = (evals.on.sum(axis=1) + ready < plan.pipeline) & (cash >= terms.fee - EPS)
            opening = np.zeros_like(evals.on)
            opening[np.arange(paths), np.argmax(~evals.on, axis=1)] = buy
            evals.open(opening)
            bought += buy
            cash -= buy * terms.fee
            lowest = np.minimum(lowest, cash - plan.budget)

            opened = balance.copy()
            for k in range(trades.shape[2]):
                r = trades[:, d, k, None]
                go = live & on & ~waiting & (rest <= today) & ~np.isnan(r) & ~_done_for_today(balance, opened, plan.funded_risk_pct, terms)
                if not go.any():
                    continue
                balance = np.where(go, balance + plan.funded_risk_pct * np.nan_to_num(r), balance)
                gone = go & ((balance <= -terms.max_loss_pct + EPS) | (balance - opened <= -terms.daily_loss_pct + EPS))
                out = go & ~gone & (balance <= -plan.drop_pct + EPS) if plan.drop_pct is not None else np.zeros_like(gone)
                lost += gone.sum(axis=1)
                dropped += out.sum(axis=1)
                live &= ~(gone | out)
                if not terms.good_days:
                    waiting |= live & go & (balance >= plan.payout_pct - EPS)
            good += live & (balance - opened >= terms.good_day_pct - EPS) & (balance > opened)
            waiting |= live & (balance >= plan.payout_pct - EPS) & (good >= terms.good_days)
            due = waiting & live & (calendar - cycle >= np.where(first, terms.first_payout_days, terms.payout_days))
            if due.any():
                profit = np.minimum(balance, terms.payout_cap_pct) if terms.payout_cap_pct is not None else balance
                amount = np.where(due, profit * terms.size * terms.split_pct / 10_000, 0).sum(axis=1)
                back = (due & first).sum(axis=1) * terms.fee if terms.fee_refund else np.zeros(paths)
                paid += amount
                refunds += back
                cash += amount + back
                payouts += due.sum(axis=1)
                first &= ~due
                waiting &= ~due
                balance[due], good[due], cycle[due], rest[due] = 0, 0, calendar, today + 1 + plan.rest_weeks * DAYS
            passed, _, _ = evals.day(trades[:, d])
            ready += passed.sum(axis=1)
        curve[w + 1] = cash - plan.budget
    net = cash - plan.budget
    bands = np.percentile(curve, [5, 25, 50, 75, 95], axis=1)
    fees = bought * terms.fee
    return {"net": {"mean": float(net.mean()), **{k: float(v) for k, v in zip(("p5", "p25", "p50", "p75", "p95"), bands[:, -1], strict=True)}},
            "margin": float(1.96 * net.std() / math.sqrt(paths)), "loss_pct": float(100 * (net < 0).mean()),
            "broke_pct": float(100 * ((cash < terms.fee) & ~live.any(axis=1) & ~evals.on.any(axis=1) & (ready == 0)).mean()),
            "no_payout_pct": float(100 * (payouts == 0).mean()),
            "fees": float(fees.mean()), "paid": float(paid.mean()), "refunds": float(refunds.mean()), "bought": float(bought.mean()),
            "funded": float(funded.mean()), "payouts": float(payouts.mean()), "lost": float(lost.mean()), "dropped": float(dropped.mean()),
            "out_of_pocket": {"p50": float(-np.median(lowest)), "p95": float(-np.percentile(lowest, 5))},
            # the share of payouts a firm could refuse before the average result reaches zero, if nothing else changed
            "refusal_pct": float(100 * max(0.0, net.mean()) / (paid.mean() + refunds.mean())) if paid.any() else None,
            "fan": {"x": list(range(plan.weeks + 1)), "unit": "week",
                    **{k: np.round(v, 2).tolist() for k, v in zip(("p5", "p25", "p50", "p75", "p95"), bands, strict=True)}}}


# ------------------------------------------------------------------------------------------------------------ the page
def simulate(cfg: AccountsConfig, report: dict[str, Any] | None = None, note: Callable[[float, str], None] = lambda p, m: None,
             cancelled: Callable[[], bool] = lambda: False) -> dict[str, Any] | None:
    """Both methods next to plainer ones. Every method gets the same simulated trades, so differences come from the method."""
    if report is None:
        m = cfg.model
        trader = {"name": None, "expectancy_r": m.expectancy, "win_rate_pct": m.win_rate_pct, "average_win_r": m.reward - m.cost_r,
                  "trades_per_week": m.trades_per_week, "trades": None, "weeks": None}
        weeks = lambda: model_weeks(m, cfg.paths, cfg.seed)  # noqa: E731
    else:
        grid, facts = report_grid(report)
        trader = {"name": report["name"], **facts}
        weeks = lambda: report_weeks(grid, cfg.paths, cfg.seed)  # noqa: E731
    terms, plan = cfg.terms, cfg.plan
    full_win = cfg.bullet.full_win_r or (cfg.model.reward if report is None else trader["average_win_r"] or 1.0)
    bullet = cfg.bullet.model_copy(update={"kind": "bullet", "full_win_r": full_win})
    large, small = Sizing(kind="fixed", risk_pct=bullet.risk_pct), Sizing(kind="fixed", risk_pct=1)
    sizes = [("bullet", bullet), ("large", large), ("small", small)]
    door = plan.model_dump()
    plans = [("door", large, door),
             ("together", large, {**door, "stagger": False, "rest_weeks": 0}),
             ("keep", large, {**door, "drop_pct": None}),
             ("steady", small, {**door, "drop_pct": None}),
             ("single", small, {**door, "drop_pct": None, "accounts": 1, "pipeline": 1, "stagger": False, "rest_weeks": 0})]
    total = len(sizes) + len(plans)
    evaluations, accounts = [], []
    for i, (key, sizing) in enumerate(sizes):
        if cancelled():
            return None
        note(i / total, "Simulating evaluations")
        evaluations.append({"key": key, **challenge(weeks(), terms, sizing, cfg.paths)})
    for i, (key, sizing, fields) in enumerate(plans):
        note((len(sizes) + i) / total, "Simulating funded accounts")
        out = revolve(weeks(), terms, sizing, Plan(**fields), cfg.paths, cancelled)
        if out is None:
            return None
        accounts.append({"key": key, **out})
    reference = 100 * math.prod(terms.max_loss_pct / (terms.max_loss_pct + t) for t in terms.targets_pct)
    return {"config": {**cfg.model_dump(), "bullet": bullet.model_dump()}, "trader": trader, "evaluations": evaluations, "no_edge_pct": reference,
            "ladder": [ladder(terms, bullet, i) for i in range(len(terms.targets_pct))], "accounts": accounts}
