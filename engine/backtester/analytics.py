"""Performance measures, Monte Carlo and prop-firm checks for a finished run."""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any

import numpy as np
import pandas as pd

from .bars import Bars, day_to_iso
from .engine import RunResult, Trade

PERCENTILES = (5, 25, 50, 75, 95)


def _num(x: Any) -> float | None:
    return None if x is None or not math.isfinite(x) else float(x)


def drawdown(equity: np.ndarray, start: float) -> np.ndarray:
    """Percent below the highest equity so far, counting the starting capital as the first peak."""
    peak = np.maximum.accumulate(np.maximum(equity, start))
    return (peak - equity) / peak * 100


def weekday_equity(days: np.ndarray, equity: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Weekend results of seven-day markets are folded into the next weekday, so ratios use 252 days a year."""
    keep = (days + 3) % 7 < 5
    if len(keep):
        keep[-1] = True
    return days[keep], equity[keep]


def trade_stats(trades: list[Trade]) -> dict[str, Any]:
    net = np.array([t.net for t in trades])
    wins, losses = net[net > 0], net[net <= 0]
    r = np.array([t.r for t in trades if math.isfinite(t.r)])
    streak = longest = 0
    for t in sorted(trades, key=lambda t: t.exit_ts):
        streak = streak + 1 if t.net <= 0 else 0
        longest = max(longest, streak)
    held = [t.exit_day - t.entry_day for t in trades]
    return {
        "trades": len(trades), "wins": len(wins), "win_rate_pct": 100 * len(wins) / len(net) if len(net) else None,
        "net_profit": float(net.sum()) if len(net) else 0.0,
        "gross_profit": float(wins.sum()), "gross_loss": float(-losses.sum()),
        "profit_factor": _num(wins.sum() / -losses.sum()) if len(losses) and losses.sum() < 0 else None,
        "avg_win": _num(wins.mean()) if len(wins) else None, "avg_loss": _num(losses.mean()) if len(losses) else None,
        "expectancy": _num(net.mean()) if len(net) else None, "expectancy_r": _num(r.mean()) if len(r) else None,
        "best_trade": _num(net.max()) if len(net) else None, "worst_trade": _num(net.min()) if len(net) else None,
        "longest_losing_streak": longest, "avg_days_held": float(np.mean(held)) if held else None,
        "spread": sum(t.spread_cost for t in trades), "slippage": sum(t.slippage_cost for t in trades),
        "commission": sum(t.commission for t in trades), "swap": sum(t.swap for t in trades),
        "price_profit": sum(t.gross for t in trades),
    }


def equity_stats(eq: dict[str, list], capital: float) -> dict[str, Any]:
    days, equity = np.asarray(eq["day"], dtype=np.int64), np.asarray(eq["equity"], dtype=float)
    if not len(days):
        return {"final_equity": capital, "return_pct": 0.0, "cagr_pct": None, "max_drawdown_pct": 0.0, "sharpe": None,
                "sortino": None, "calmar": None, "max_drawdown_days": 0, "exposure_pct": 0.0,
                "max_intraday_drawdown_pct": 0.0, "years": 0.0}
    years = max((days[-1] - days[0] + 1) / 365.25, 1 / 365.25)
    final = float(equity[-1])
    dd = drawdown(equity, capital)
    peaks = np.maximum.accumulate(np.maximum(np.asarray(eq["high"], dtype=float), capital))
    intraday = float(((peaks - np.asarray(eq["low"], dtype=float)) / peaks).max() * 100)
    _, we = weekday_equity(days, equity)
    ret = np.diff(np.r_[capital, we]) / np.r_[capital, we[:-1]]
    sd = ret.std(ddof=1) if len(ret) > 1 else 0.0
    down = math.sqrt(float(np.mean(np.minimum(ret, 0) ** 2))) if len(ret) else 0.0
    cagr = ((final / capital) ** (1 / years) - 1) * 100 if final > 0 else -100.0
    last_peak, longest, peak = int(days[0]), 0, capital
    for d, e in zip(days, equity, strict=True):
        if e >= peak:
            peak, last_peak = e, int(d)
        longest = max(longest, int(d) - last_peak)
    return {
        "final_equity": final, "return_pct": (final / capital - 1) * 100, "cagr_pct": cagr if years >= 0.5 else None,
        "years": years, "max_drawdown_pct": float(dd.max()), "max_intraday_drawdown_pct": intraday,
        "max_drawdown_days": longest, "sharpe": _num(ret.mean() / sd * math.sqrt(252)) if sd > 0 else None,
        "sortino": _num(ret.mean() / down * math.sqrt(252)) if down > 0 else None,
        "calmar": _num(cagr / dd.max()) if dd.max() > 0 and years >= 0.5 else None,
        "exposure_pct": 100 * float(np.mean(np.asarray(eq["open_positions"]) > 0)),
    }


def period_returns(eq: dict[str, list], capital: float) -> tuple[list[dict], list[dict]]:
    if not eq["day"]:
        return [], []
    s = pd.Series(eq["equity"], index=pd.to_datetime([day_to_iso(d) for d in eq["day"]]))

    def table(key):
        out, prev = [], capital
        for k, g in s.groupby(key):
            dd = drawdown(g.to_numpy(), prev).max()
            out.append((k, (g.iloc[-1] / prev - 1) * 100, float(dd)))
            prev = g.iloc[-1]
        return out

    yearly = [{"year": int(k), "return_pct": float(v), "max_drawdown_pct": dd} for k, v, dd in table(s.index.year)]
    monthly = [{"year": int(k.year), "month": int(k.month), "return_pct": float(v)} for k, v, _ in table(s.index.to_period("M"))]
    return yearly, monthly


def summarize(result: RunResult, capital: float) -> dict[str, Any]:
    trades = result.trades
    yearly, monthly = period_returns(result.equity, capital)
    by_market, by_exit, by_setup = defaultdict(list), defaultdict(list), defaultdict(list)
    for t in trades:
        by_market[t.symbol].append(t)
        by_exit[t.exit_reason].append(t)
        by_setup[t.setup].append(t)
    keys = ("trades", "win_rate_pct", "net_profit", "profit_factor", "expectancy_r", "swap", "avg_days_held")
    group = lambda d, name: [  # noqa: E731
        {name: k, **{x: st[x] for x in keys}} for k, v in sorted(d.items()) for st in [trade_stats(v)]]
    return {**equity_stats(result.equity, capital), **trade_stats(trades), "capital": capital, "yearly": yearly,
            "monthly": monthly, "by_market": group(by_market, "market"), "by_exit": group(by_exit, "reason"),
            "by_setup": group(by_setup, "setup") if len(by_setup) > 1 else [],
            "gap_fills": sum(t.gap for t in trades), "same_bar_trades": sum(t.ambiguous for t in trades)}


def buy_and_hold(bars: dict[str, Bars], days: list[int], capital: float, start_day: int) -> list[float]:
    """Equal amounts bought in each market at its first close in the test, held without costs or rebalancing."""
    out = np.zeros(len(days))
    axis = np.asarray(days, dtype=np.int64)
    for b in bars.values():
        inside = b.day >= start_day
        s = pd.Series(b.close[inside], index=b.day[inside]).groupby(level=0).last()
        s = s.reindex(np.union1d(s.index, axis)).ffill().bfill().reindex(axis)
        out += capital / len(bars) * s.to_numpy() / s.iloc[0]
    return out.tolist()


# -------------------------------------------------------------------- prop-firm rules
def prop_check(eq: dict[str, list], rules: dict[str, Any], capital: float, *, first: int = 0, scale: float = 1.0,
               shift: float = 0.0, carried: dict[int, float] | None = None) -> dict[str, Any]:
    """Walk the account day by day through a challenge: which rule decides it, and when.

    Daily loss uses the worst intraday equity of the day. Daily bars place every market's low at the same moment, so
    the check is stricter than live trading would be. The open-loss limit adds up, for every bar, the worst price of
    each position open in that bar. Trades that followed one another are never added together.

    `first` starts the challenge on a later day of the run, with every amount multiplied by `scale` and account values
    then moved by `shift`. `carried` gives the
    open result of positions held at that moment, by trade id: the challenge treats them as bought at that price."""
    target = rules.get("profit_target_pct")
    daily = rules.get("daily_loss_pct")
    total = rules.get("max_loss_pct")
    floating = rules.get("floating_loss_pct")
    kind = rules.get("drawdown_type", "static")
    carried = carried or {}
    peak = capital
    prev_equity = prev_balance = capital
    traded = 0
    profits: list[float] = []
    reached = None
    pause = rules.get("daily_loss_action") == "pause"
    n = len(eq["day"])
    out: dict[str, Any] = {"result": "open", "day": None, "days": n - first, "worst_daily_loss_pct": 0.0,
                           "worst_open_loss_pct": 0.0, "closest_to_limit_pct": None, "paused_days": 0, "overnight_days": 0}
    room_min = math.inf
    for i in range(first, n):
        d, days = eq["day"][i], i - first + 1
        positions = eq["open"][i] if "open" in eq else {}
        low, high, equity = (eq[key][i] * scale + shift for key in ("low", "high", "equity"))
        # until a carried position closes, its earlier profit is part of the challenge's starting balance
        balance = (eq["balance"][i] + sum(v for k, v in carried.items() if positions.get(k, (None,))[0] is not None)) * scale + shift
        moments = eq["moments"][i].values() if "moments" in eq else [positions]
        open_loss = 0.0
        for together in moments:
            result = sum(worst - carried.get(k, 0.0) if end is not None else min(worst - carried.get(k, 0.0), 0.0)
                         for k, (end, worst) in together.items())
            open_loss = max(open_loss, -result * scale / capital * 100)
        out["worst_open_loss_pct"] = max(out["worst_open_loss_pct"], open_loss)
        if kind == "trailing_intraday":
            peak = max(peak, high)
        floor = None
        if total is not None:
            floor = capital * (1 - total / 100) if kind == "static" else peak - capital * total / 100
            if kind != "static" and rules.get("trail_locks_at_start"):
                floor = min(floor, capital)
            room_min = min(room_min, (low - floor) / capital * 100)
        base = max(prev_balance, prev_equity) if rules.get("daily_loss_basis") == "max_balance_equity" else prev_balance
        size = capital if rules.get("daily_loss_basis") == "initial" else base
        loss = (base - low) / size * 100
        out["worst_daily_loss_pct"] = max(out["worst_daily_loss_pct"], loss)
        reason = None
        if floating is not None and open_loss >= floating:
            reason = "open loss limit"
        if daily is not None and loss >= daily:
            if pause:
                out["paused_days"] += 1
            else:
                reason = "daily loss limit"
        if floor is not None and low <= floor:
            reason = "maximum loss limit"
        if reason:
            out.update(result="failed", reason=reason, day=day_to_iso(d), days=days)
            break
        if abs(balance - prev_balance) > 1e-9 or eq["open_positions"][i]:
            traded += 1
        if eq["open_positions"][i] and not rules.get("overnight_allowed", True):
            out["overnight_days"] += 1
        profits.append(equity - prev_equity)
        prev_equity, prev_balance = equity, balance
        peak = max(peak, equity)
        gain = (equity / capital - 1) * 100
        if target is not None and gain >= target:
            reached = reached or day_to_iso(d)
            cap = rules.get("consistency_pct")
            consistent = cap is None or max(profits) <= (equity - capital) * cap / 100
            if traded >= (rules.get("min_days") or 0) and consistent:
                out.update(result="passed", day=day_to_iso(d), days=days)
                break
        if rules.get("max_days") and d - eq["day"][first] + 1 >= rules["max_days"]:
            out.update(result="failed", reason="time limit", day=day_to_iso(d), days=days)
            break
    out["target_first_reached"] = reached
    out["closest_to_limit_pct"] = _num(room_min)
    return out


def prop_rolling(eq: dict[str, list], rules: dict[str, Any], capital: float, *, sized_on: str = "equity") -> dict[str, Any]:
    """Start the same challenge on the first trading day of every month of the run. One start date says little: a
    strategy can pass from January and fail from March. The account is rebased to the starting capital each time.

    `sized_on` is what the strategy measures its risk on: "equity", "high_water" or "initial". Results are multiplied to
    fit a new account on that same measure, and the balance is then moved to the starting capital. Multiplying by equity
    alone would inflate the losses of a run that risks fixed amounts after its account has shrunk."""
    rows, last = [], None
    for i, d in enumerate(eq["day"]):
        month = day_to_iso(d)[:7]
        if month == last:
            continue
        last = month
        held = eq["open"][i - 1] if i and "open" in eq else {}
        begin = eq["equity"][i - 1] if i else capital
        scale = capital / {"initial": capital, "high_water": max([capital, *eq["equity"][:i]])}.get(sized_on, begin)
        r = prop_check(eq, rules, capital, first=i, scale=scale, shift=capital - begin * scale,
                       carried={k: end for k, (end, _) in held.items() if end is not None})
        rows.append({"start": day_to_iso(d), "result": r["result"], "reason": r.get("reason"), "days": r["days"]})
    done = [r for r in rows if r["result"] != "open"]
    passed = [r for r in rows if r["result"] == "passed"]
    return {"starts": len(rows), "passed": len(passed), "failed": len(done) - len(passed), "open": len(rows) - len(done),
            "pass_pct": 100 * len(passed) / len(done) if done else None,
            "median_days_to_pass": float(np.median([r["days"] for r in passed])) if passed else None, "rows": rows}


# -------------------------------------------------------------------- Monte Carlo
def monte_carlo(result: RunResult, capital: float, *, method: str = "blocks", runs: int = 10_000, seed: int = 42,
                block_days: int = 20, dd_limit_pct: float = 30.0, extra_cost_pct: float = 0.0, skip_pct: float = 0.0,
                rules: dict[str, Any] | None = None) -> dict[str, Any]:
    """Resample the run into many alternative histories.

    blocks:  random stretches of consecutive days, so streaks and overlapping positions stay together.
    trades:  each trade's return on equity drawn at random with replacement.
    shuffle: the same trades in random order. The end result never changes, only the path.
    `extra_cost_pct` raises the run's own trading costs by up to this percentage, drawn per trade; `skip_pct` drops
    trades at random. Both apply to the trade-based methods."""
    if method not in ("blocks", "trades", "shuffle"):
        raise ValueError("method must be blocks, trades or shuffle")
    if not 100 <= runs <= 50_000:
        raise ValueError("choose between 100 and 50,000 simulations")
    rng = np.random.default_rng(seed)
    if method == "blocks":
        days, eq = weekday_equity(np.asarray(result.equity["day"], dtype=np.int64), np.asarray(result.equity["equity"], dtype=float))
        base = np.diff(np.r_[capital, eq]) / np.r_[capital, eq[:-1]]
        costs = None
    else:
        ordered = sorted((t for t in result.trades if t.closed), key=lambda t: t.exit_ts)
        base = np.array([t.net / t.equity_at_entry for t in ordered])
        costs = np.array([(t.spread_cost + t.slippage_cost + t.commission - min(t.swap, 0)) / t.equity_at_entry for t in ordered])
    n = len(base)
    if n < 10:
        raise ValueError("Monte Carlo needs at least 10 trades or days.")
    finals, dds, fans = np.empty(runs), np.empty(runs), []
    passed = failed = 0
    grid = np.unique(np.linspace(0, n - 1, min(n, 200)).astype(int))
    chunk = max(1, min(runs, 4_000_000 // n))
    done = 0
    while done < runs:
        k = min(chunk, runs - done)
        if method == "blocks":
            pieces = math.ceil(n / block_days)
            starts = rng.integers(0, n, size=(k, pieces))
            idx = ((starts[:, :, None] + np.arange(block_days)) % n).reshape(k, -1)[:, :n]
        elif method == "trades":
            idx = rng.integers(0, n, size=(k, n))
        else:
            idx = np.argsort(rng.random((k, n)), axis=1)
        ret = base[idx]
        if costs is not None and extra_cost_pct > 0:
            ret = ret - costs[idx] * rng.random((k, n)) * extra_cost_pct / 100
        if costs is not None and skip_pct > 0:
            ret = np.where(rng.random((k, n)) < skip_pct / 100, 0.0, ret)
        curve = np.cumprod(np.maximum(1 + ret, 0.0), axis=1)
        peak = np.maximum.accumulate(np.maximum(curve, 1.0), axis=1)
        finals[done:done + k] = curve[:, -1]
        dds[done:done + k] = ((peak - curve) / peak).max(axis=1) * 100
        fans.append(curve[:, grid].astype(np.float32))
        if rules and method == "blocks":
            p, f = _prop_paths(ret, curve, peak, rules)
            passed, failed = passed + p, failed + f
        done += k
    fan = np.percentile(np.concatenate(fans), PERCENTILES, axis=0) * capital
    pct = lambda a: {f"p{p}": float(np.percentile(a, p)) for p in PERCENTILES}  # noqa: E731
    fin = finals * capital
    out = {
        "method": method, "runs": runs, "seed": seed, "sample_size": n, "block_days": block_days if method == "blocks" else None,
        "extra_cost_pct": extra_cost_pct if costs is not None else None, "skip_pct": skip_pct if costs is not None else None,
        "final_equity": pct(fin), "max_drawdown_pct": pct(dds), "prob_loss_pct": float((fin < capital * (1 - 1e-9)).mean() * 100),
        "dd_limit_pct": dd_limit_pct, "prob_dd_over_limit_pct": float((dds > dd_limit_pct).mean() * 100),
        "prob_halved_pct": float((dds >= 50).mean() * 100),
        "fan": {"x": (grid + 1).tolist(), "unit": "trading day" if method == "blocks" else "trade",
                **{f"p{p}": fan[i].tolist() for i, p in enumerate(PERCENTILES)}},
        "final_hist": _hist(fin), "dd_hist": _hist(dds),
        "actual": {"final_equity": float(result.equity["equity"][-1]),
                   "max_drawdown_pct": float(drawdown(np.asarray(result.equity["equity"]), capital).max())},
    }
    if rules and method == "blocks" and rules.get("floating_loss_pct") is None:
        # simulated paths only have end-of-day equity, which cannot show how much of a loss was still open
        out["prop"] = {"pass_pct": 100 * passed / runs, "fail_pct": 100 * failed / runs,
                       "open_pct": 100 * (runs - passed - failed) / runs}
    return out


def _hist(a: np.ndarray, bins: int = 40) -> dict[str, list]:
    if np.ptp(a) <= 1e-9 * max(1.0, abs(float(a[0]))):
        return {"edges": [float(a[0]), float(a[0])], "counts": [len(a)]}  # shuffling never changes the end result
    if a.min() > 0 and np.percentile(a, 99) > 8 * np.percentile(a, 1):
        edges = np.geomspace(a.min(), a.max(), bins + 1)  # compounding spreads results over multiples, not amounts
        edges[0], edges[-1] = a.min(), a.max()
        counts, edges = np.histogram(a, bins=edges)
    else:
        counts, edges = np.histogram(a, bins=bins)
    return {"edges": edges.tolist(), "counts": counts.tolist()}


def _prop_paths(ret: np.ndarray, curve: np.ndarray, peak: np.ndarray, rules: dict[str, Any]) -> tuple[int, int]:
    """Challenge outcome of each simulated path from end-of-day equity. Intraday dips are not visible here, so real
    failure odds are higher."""
    k, n = ret.shape
    fail = np.zeros((k, n), dtype=bool)
    if rules.get("daily_loss_pct") is not None and rules.get("daily_loss_action") != "pause":
        prev = np.concatenate([np.ones((k, 1)), curve[:, :-1]], axis=1)
        fail |= -ret * (prev if rules.get("daily_loss_basis") == "initial" else 1) * 100 >= rules["daily_loss_pct"]
    if rules.get("max_loss_pct") is not None:
        m = rules["max_loss_pct"] / 100
        floor = 1 - m if rules.get("drawdown_type", "static") == "static" else peak - m
        if rules.get("drawdown_type", "static") != "static" and rules.get("trail_locks_at_start"):
            floor = np.minimum(floor, 1.0)
        fail |= curve <= floor
    first_fail = np.where(fail.any(axis=1), fail.argmax(axis=1), n)
    if rules.get("profit_target_pct") is None:
        return 0, int((first_fail < n).sum())
    ok = curve >= 1 + rules["profit_target_pct"] / 100
    ok[:, : max(0, (rules.get("min_days") or 0) - 1)] = False
    first_ok = np.where(ok.any(axis=1), ok.argmax(axis=1), n)
    return int((first_ok < first_fail).sum()), int((first_fail < first_ok).sum())
