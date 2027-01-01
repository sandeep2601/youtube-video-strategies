"""Metrics, Monte Carlo, prop-firm rules, walk-forward, storage and API."""

from __future__ import annotations

import time
from datetime import date

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backtester import analytics, api, data, export
from backtester.bars import iso_to_day
from backtester.data import BarStore, server_to_utc
from backtester.optimize import OptimizeConfig, RevealConfig, luck_sharpe, optimize, reveal, split
from backtester.runs import PortfolioStore, RunStore
from backtester.service import RunConfig, instruments, make_engine
from backtester.walkforward import WalkForwardConfig, make_folds, walk_forward

from .test_engine import daily, run, walk
from .test_fair_pricing import play, saw
from backtester.engine import Engine, Instrument
from backtester.fills import EntryOrder
from backtester.strategies.base import Strategy
from backtester.strategies.turtle import Turtle


def curve(values, open_positions=0, lows=None, start="2024-01-01"):
    d = iso_to_day(start)
    days = [x for x in range(d, d + 2 * len(values) + 7) if (x + 3) % 7 < 5][: len(values)]
    return {"day": days, "equity": list(values), "low": list(lows or values), "high": list(values), "balance": list(values),
            "open_positions": [open_positions] * len(values)}


# ---------------------------------------------------------------- metrics
def test_drawdown_and_return_by_hand():
    s = analytics.equity_stats(curve([110, 120, 90, 130]), 100)
    assert s["max_drawdown_pct"] == pytest.approx(25)
    assert s["return_pct"] == pytest.approx(30)
    # a loss from the first day counts against the starting capital
    assert analytics.equity_stats(curve([80, 90]), 100)["max_drawdown_pct"] == pytest.approx(20)


def test_yearly_returns_compound_to_the_total():
    bars = walk(900, 5)
    r = run(Turtle(), bars)
    s = analytics.summarize(r, 10_000)
    assert np.prod([1 + y["return_pct"] / 100 for y in s["yearly"]]) == pytest.approx(s["final_equity"] / 10_000)
    assert np.prod([1 + m["return_pct"] / 100 for m in s["monthly"]]) == pytest.approx(s["final_equity"] / 10_000)
    assert s["profit_factor"] == pytest.approx(s["gross_profit"] / s["gross_loss"])


# ---------------------------------------------------------------- Monte Carlo
@pytest.fixture(scope="module")
def result():
    return run(Turtle(), walk(1500, 11))


def test_shuffle_keeps_the_end_result(result):
    mc = analytics.monte_carlo(result, 10_000, method="shuffle", runs=500)
    assert mc["final_equity"]["p5"] == pytest.approx(mc["final_equity"]["p95"])
    assert mc["max_drawdown_pct"]["p95"] > mc["max_drawdown_pct"]["p5"]


def test_monte_carlo_is_repeatable_and_centred(result):
    a = analytics.monte_carlo(result, 10_000, runs=4000)
    assert a["final_equity"] == analytics.monte_carlo(result, 10_000, runs=4000)["final_equity"]
    # the median path of a resampled history sits near the real one
    assert a["final_equity"]["p25"] < a["actual"]["final_equity"] < a["final_equity"]["p75"]


def test_extra_costs_lower_the_outcome():
    from backtester.engine import Instrument

    r = run(Turtle(), walk(1500, 11), Instrument("X", spread=0.2, slippage=0.1, leverage=1000))
    plain = analytics.monte_carlo(r, 10_000, method="trades", runs=3000)
    worse = analytics.monte_carlo(r, 10_000, method="trades", runs=3000, extra_cost_pct=200)
    assert worse["final_equity"]["p50"] < plain["final_equity"]["p50"]


# ---------------------------------------------------------------- prop-firm rules
RULES = {"profit_target_pct": 8, "daily_loss_pct": 5, "daily_loss_basis": "max_balance_equity", "max_loss_pct": 10, "drawdown_type": "static"}


def test_static_challenge_passes_and_fails():
    assert analytics.prop_check(curve([103, 106, 108.5]), RULES, 100)["result"] == "passed"
    r = analytics.prop_check(curve([98, 96, 94, 92, 89.9]), RULES, 100)
    assert (r["result"], r["reason"], r["days"]) == ("failed", "maximum loss limit", 5)


def test_daily_loss_uses_the_intraday_low():
    r = analytics.prop_check(curve([101, 102], lows=[100, 95.9]), RULES, 100)
    assert (r["result"], r["reason"]) == ("failed", "daily loss limit")  # 101 to 95.9 is 5.05%
    paused = analytics.prop_check(curve([101, 102], lows=[100, 95.9]), {**RULES, "daily_loss_action": "pause"}, 100)
    assert (paused["result"], paused["paused_days"]) == ("open", 1)


def test_trailing_floor_follows_the_peak_and_can_lock():
    path = curve([103, 106, 107, 102, 101, 98.5])
    trailing = {"max_loss_pct": 4, "drawdown_type": "trailing_eod"}
    assert analytics.prop_check(path, trailing, 100)["days"] == 4  # floor 103, equity 102
    locked = analytics.prop_check(path, {**trailing, "trail_locks_at_start": True}, 100)
    assert (locked["result"], locked["days"]) == ("failed", 6)  # floor stops at 100


def test_minimum_days_and_consistency_delay_a_pass():
    path = curve([109, 109.5, 110, 111], open_positions=1)
    assert analytics.prop_check(path, {**RULES, "min_days": 3}, 100)["days"] == 3
    assert analytics.prop_check(path, {**RULES, "consistency_pct": 40}, 100)["result"] == "open"


def test_monthly_starts_rebase_the_account():
    r = analytics.prop_rolling(curve(list(100 * 1.01 ** np.arange(1, 90))), RULES, 100)
    assert r["starts"] == 5 and r["passed"] == 4 and r["median_days_to_pass"] == 8


def test_monthly_starts_scale_with_what_the_size_is_based_on():
    # the account halves in January, then loses 0.6 a day for three days in February: 1.2% of what is left each day
    path = curve([50] * 31 + [49.4, 48.8, 48.2] + [48.2] * 20, start="2024-01-01")
    k = next(i for i, d in enumerate(path["day"]) if d >= iso_to_day("2024-02-01"))
    path["open"] = [{}] * k + [{1: [None, -0.6]}] * 3 + [{}] * (len(path["day"]) - k - 3)
    rules = {**RULES, "floating_loss_pct": 1}
    scaled, fixed, highest = (analytics.prop_rolling(path, rules, 100, sized_on=x)["rows"][1] for x in ("equity", "initial", "high_water"))
    assert scaled["result"] == "failed" and scaled["reason"] == "open loss limit"
    assert fixed["result"] == highest["result"] == "open"  # 0.6% of 100 is inside the limit


def test_open_loss_limit_counts_positions_that_are_still_open_or_just_closed():
    rules = {"floating_loss_pct": 1}
    path = {**curve([100, 100, 100]), "open": [{1: [0.2, -0.6], 2: [0.1, -0.3]}, {1: [0.0, -0.6], 2: [0.0, -0.5]}, {}]}
    r = analytics.prop_check(path, rules, 100)
    assert (r["result"], r["reason"], r["days"]) == ("failed", "open loss limit", 2)
    assert r["worst_open_loss_pct"] == pytest.approx(1.1)
    stopped = {**curve([98.5]), "open": [{1: [None, -1.5], 2: [None, 2.0]}]}  # a closed winner hides nothing
    assert analytics.prop_check(stopped, rules, 100)["reason"] == "open loss limit"


def test_open_loss_adds_only_trades_open_at_the_same_time():
    # three trades of one day, each stopped for about 1% before the next begins
    rows = {"09:35": (1000, 1000, 899, 900), **saw("09:36", 6)}
    r = play(rows, {"signal": "displacement"})
    assert len(r.trades) == 3 and sum(t.net for t in r.trades) == pytest.approx(-3000)
    assert analytics.prop_check(r.equity, {"floating_loss_pct": 5}, 100_000)["worst_open_loss_pct"] == pytest.approx(1)
    # two markets held together through the same bars do add up
    both = {"X": daily([(100, 100, 100, 100), (100, 100, 90, 95), (95, 96, 94, 95)]), "Y": daily([(100, 100, 100, 100), (100, 100, 95, 98), (98, 99, 97, 98)])}
    inst = {s: Instrument(s, leverage=1000) for s in both}

    class Buy(Strategy):
        params, timeframes, default_timeframe = (), ("1d",), "1d"

        def on_day(self, ctx, symbol, day):
            if ctx.completed_days(symbol) == 0:
                ctx.enter(EntryOrder(symbol, 1, "market", 1))

    b = both["X"]
    r = Engine(Buy(), both, inst, capital=100, start_day=int(b.day[0]), end_day=int(b.day[-1])).run()
    assert analytics.prop_check(r.equity, {"floating_loss_pct": 50}, 100)["worst_open_loss_pct"] == pytest.approx(15)


def test_a_challenge_started_mid_trade_does_not_inherit_its_profit():
    # January ends with +10 open. It closes at +10 in February, after which the account is flat.
    path = curve([110] * 40, start="2024-01-15")
    k = next(i for i, d in enumerate(path["day"]) if d >= iso_to_day("2024-02-01"))
    path["balance"] = [100] * (k + 1) + [110] * (39 - k)
    path["open"] = [{1: [10, 10]}] * (k + 1) + [{1: [None, 10]}] + [{}] * (38 - k)
    r = analytics.prop_rolling(path, {**RULES, "floating_loss_pct": 1}, 100)
    assert [x["result"] for x in r["rows"]] == ["passed", "open", "open"]  # nothing was lost, so nothing may fail


def test_engine_reports_open_results_that_add_up():
    r = run(Turtle(), walk(900, 5))
    eq = r.equity
    for i in range(len(eq["day"])):
        ends = [end for end, _ in eq["open"][i].values() if end is not None]
        assert len(ends) == eq["open_positions"][i]
        assert eq["balance"][i] + sum(ends) == pytest.approx(eq["equity"][i])
        assert all(end is None or worst <= end for end, worst in eq["open"][i].values())
    assert {k for row in eq["open"] for k in row} == {t.id for t in r.trades}


# ---------------------------------------------------------------- data
def test_mt5_server_midnight_is_1700_new_york_all_year():
    for stamp, utc in (("2026-01-15 00:00", "2026-01-14 22:00"), ("2026-07-15 00:00", "2026-07-14 21:00")):
        got = server_to_utc(np.array([pd.Timestamp(stamp).timestamp()]))[0]
        assert got == pd.Timestamp(utc, tz="UTC")


def test_clean_repairs_and_drops():
    idx = pd.date_range("2024-01-01", periods=3, tz="UTC")
    df = pd.DataFrame({"open": [10, 10, np.nan], "high": [9, 11, 11], "low": [9, 9, 9], "close": [10, 10, 10], "volume": 0.0}, index=idx)
    out, dropped = data.clean(df)
    assert dropped == 1 and out["high"].iloc[0] == 10


# ---------------------------------------------------------------- walk-forward
def test_folds_do_not_overlap():
    folds = make_folds(date(2016, 1, 1), date(2026, 10, 20), 36, 12, False)
    assert folds[0] == (date(2016, 1, 1), date(2018, 12, 31), date(2019, 1, 1), date(2019, 12, 31))
    assert all(a[3] < b[2] and a[1] < a[2] for a, b in zip(folds, folds[1:], strict=False))
    assert folds[-1][3] == date(2026, 10, 20)


def fake_bars(symbols=("US500", "XAUUSD"), n=1300):
    out = {}
    for i, s in enumerate(symbols):
        b = walk(n, 20 + i, symbol=s, start="2019-01-01")
        out[s] = b
    return out


CFG = {"strategy": "revelio-turtle", "timeframe": "1d", "markets": ["US500", "XAUUSD"], "start": "2020-01-01", "end": "2023-12-20",
       "capital": 100_000, "broker": "fxpro"}


def test_walk_forward_unseen_fold_matches_a_direct_run():
    cfg, bars = RunConfig(**CFG), fake_bars()
    wf = walk_forward(cfg, WalkForwardConfig(grid={"entry_days": [10, 20]}, in_months=18, out_months=6), bars, {}, workers=1)
    f = wf["folds"][0]
    e = make_engine(cfg, bars, {}, instruments(cfg, bars), params={**cfg.params, **f["chosen"]}, start=iso_to_day(f["out_start"]),
                    end=iso_to_day(f["out_end"])).run()
    assert f["out"]["final_equity"] == pytest.approx(e.stats["final_equity"])
    assert wf["tuned_curve"]["equity"][-1] == pytest.approx(100_000 * np.prod([x["out"]["final_equity"] / 100_000 for x in wf["folds"]]))


# ---------------------------------------------------------------- optimize
GRID = {"entry_days": [10, 20, 30], "atr_mult": [2, 3]}


def test_hidden_period_is_whole_months_at_the_end():
    assert split(date(2016, 4, 18), date(2026, 12, 31), None) == (date(2024, 11, 1), 26)
    assert split(date(2020, 1, 1), date(2023, 12, 20), 6) == (date(2023, 7, 1), 6)
    with pytest.raises(ValueError, match="three months"):
        split(date(2024, 1, 1), date(2024, 6, 1), 5)


def test_search_never_sees_the_hidden_period():
    cfg, bars = RunConfig(**CFG, cost_scaling="fixed"), fake_bars()
    opt = OptimizeConfig(grid=GRID, hidden_months=9)
    out, log = optimize(cfg, opt, bars, {}, workers=1)
    for b in bars.values():  # wreck every hidden price: nothing in the search may change
        late = b.day >= iso_to_day(out["hidden_start"])
        for name in ("open", "high", "low", "close"):
            getattr(b, name)[late] *= 3
    again, _ = optimize(cfg, opt, bars, {}, workers=1)
    assert again["rows"] == out["rows"] and again["original"] == out["original"]
    assert out["combinations"] == 6 and len(log["tried"]) == 6  # the run's own settings are one of the six


def test_search_matches_a_direct_run_and_averages_neighbours():
    cfg, bars = RunConfig(**CFG), fake_bars()
    out, log = optimize(cfg, OptimizeConfig(grid=GRID, hidden_months=9), bars, {}, workers=1)
    row = {tuple(r["params"].values()): r for r in out["rows"]}
    e = make_engine(cfg, bars, {}, instruments(cfg, bars), params={**cfg.params, "entry_days": 30, "atr_mult": 3.0},
                    end=iso_to_day(out["search_end"])).run()
    assert row[30, 3]["final_equity"] == pytest.approx(e.stats["final_equity"])
    assert row[10, 2]["near"] == pytest.approx((row[20, 2]["sharpe"] + row[10, 3]["sharpe"]) / 2)
    more, log = optimize(cfg, OptimizeConfig(grid={"entry_days": [20, 40]}, hidden_months=9), bars, {}, log, workers=1)
    assert len(log["tried"]) == 7  # only 40 is new

    opened = reveal(cfg, more, log, RevealConfig(params={"entry_days": 40}), bars, {}, workers=1)
    direct = make_engine(cfg, bars, {}, instruments(cfg, bars), params={**cfg.params, "entry_days": 40},
                         start=iso_to_day(more["hidden_start"])).run()
    assert opened["reveals"][0]["chosen"]["final_equity"] == pytest.approx(direct.stats["final_equity"])
    assert reveal(cfg, more, opened, RevealConfig(params={"entry_days": 40}), bars, {}, workers=1) == opened
    with pytest.raises(ValueError, match="from the search"):
        reveal(cfg, more, log, RevealConfig(params={"entry_days": 41}), bars, {}, workers=1)


def test_luck_hurdle_matches_simulation():
    best = np.random.default_rng(1).normal(0, 1 / np.sqrt(4), (20_000, 100)).max(axis=1).mean()
    assert luck_sharpe(100, 4) == pytest.approx(best, rel=0.02)
    assert luck_sharpe(1, 4) is None


# ---------------------------------------------------------------- API
@pytest.fixture
def client(tmp_path, monkeypatch):
    bars = fake_bars()

    class Fake(BarStore):
        def get(self, source, symbol, timeframe, start_day, end_day, *, refresh=False):
            if timeframe != "1d":
                raise data.DataError("no finer bars")
            b = bars[symbol]
            return b.slice(int(np.searchsorted(b.day, start_day)), len(b))

    monkeypatch.setattr(api, "bar_store", Fake(tmp_path))
    monkeypatch.setattr(api, "run_store", RunStore(tmp_path))
    monkeypatch.setattr(api, "portfolio_store", PortfolioStore(tmp_path))
    return TestClient(api.app)


def finish(client, job_id):
    for _ in range(300):
        j = client.get(f"/api/jobs/{job_id}").json()
        if j["status"] not in ("queued", "running"):
            return j
        time.sleep(0.1)
    raise AssertionError("job did not finish")


def test_full_journey(client):
    job = finish(client, client.post("/api/backtests", json={**CFG, "prop_firm": "instantfunding-2phase"}).json()["job"])
    assert job["status"] == "done", job
    rid = job["result"]
    report = client.get(f"/api/runs/{rid}").json()
    assert report["summary"]["trades"] == len(report["trades"]) > 5
    assert report["prop"]["check"]["result"] in ("passed", "failed", "open")
    mc = client.post(f"/api/runs/{rid}/montecarlo", json={"runs": 500}).json()
    assert mc["runs"] == 500 and "prop" in mc
    ch = client.get(f"/api/runs/{rid}/chart", params={"market": "US500"}).json()
    assert len(ch["bars"]) == len(ch["lines"][0]["values"]) and ch["trades"]
    for f in ("html", "xlsx", "csv"):
        r = client.get(f"/api/runs/{rid}/export", params={"format": f})
        assert r.status_code == 200 and len(r.content) > 500
    assert client.get(f"/api/runs/{rid}/optimize").json() == {"result": None, "tried": 0, "reveals": []}
    assert client.post(f"/api/runs/{rid}/optimize/reveal", json={"params": {"entry_days": 20}}).status_code == 422
    job = finish(client, client.post(f"/api/runs/{rid}/optimize", json={"grid": {"entry_days": [10, 20]}}).json()["job"])
    assert job["status"] == "done", job
    job = finish(client, client.post(f"/api/runs/{rid}/optimize/reveal", json={"params": {"entry_days": 10}}).json()["job"])
    assert job["status"] == "done", job
    view = client.get(f"/api/runs/{rid}/optimize").json()
    assert view["tried"] == 2 and len(view["reveals"]) == 1 and view["result"]["combinations"] == 2
    assert client.get("/api/runs").json()[0]["id"] == rid
    assert client.patch(f"/api/runs/{rid}", json={"name": "Mine"}).status_code == 200
    assert client.get(f"/api/runs/{rid}").json()["name"] == "Mine"
    assert client.delete(f"/api/runs/{rid}").status_code == 200
    assert client.get(f"/api/runs/{rid}").status_code == 404


def test_portfolio_journey(client):
    ids = []
    for change in ({}, {"params": {"entry_days": 40}, "start": "2021-06-01"}):
        job = finish(client, client.post("/api/backtests", json={**CFG, **change}).json()["job"])
        assert job["status"] == "done", job
        ids.append(job["result"])
    body = {"sleeves": [{"run_id": r, "share_pct": 50} for r in ids], "limits": {"max_open_risk_pct": 2}, "prop_firm": "instantfunding-2phase"}
    job = finish(client, client.post("/api/portfolios", json=body).json()["job"])
    assert job["status"] == "done", job
    report = client.get(f"/api/portfolios/{job['result']}").json()
    assert report["config"]["start"] == "2021-06-01" and report["summary"]["trades"] == len(report["trades"]) > 5
    assert {t["symbol"] for t in report["trades"]} <= set(CFG["markets"]) and {t["sleeve"] for t in report["trades"]} == {0, 1}
    assert sum(s["net_profit"] for s in report["sleeves"]) == pytest.approx(report["summary"]["net_profit"])
    assert max(report["peaks"]["open"]) >= 1 and report["no_limits"]["trades"] >= 5 and report["monte_carlo"]["runs"] == 10_000
    assert len(report["separate"]["equity"]) == len(report["equity"]["day"]) == len(report["sleeves"][0]["result"])
    assert client.get("/api/portfolios").json()[0]["sleeves"] == [s["name"] for s in report["sleeves"]]
    assert client.patch(f"/api/portfolios/{report['id']}", json={"name": "Both"}).status_code == 200
    assert client.get("/api/portfolios").json()[0]["name"] == client.get(f"/api/portfolios/{report['id']}").json()["name"] == "Both"
    assert client.delete(f"/api/portfolios/{report['id']}").status_code == 200
    assert client.get(f"/api/portfolios/{report['id']}").status_code == 404
    assert client.post("/api/portfolios", json={"sleeves": [{"run_id": "20240101-000000-abcd", "share_pct": 50}]}).status_code == 404


@pytest.mark.parametrize(("change", "text"), [
    ({"end": "2019-01-01"}, "end date"), ({"params": {"entry_days": 1}}, "between"), ({"params": {"nope": 1}}, "unknown setting"),
    ({"params": {"mode": "day_trading"}}, "intraday"), ({"capital": 0}, "greater than 0"), ({"markets": ["ABC"]}, "unknown market")])
def test_bad_settings_give_plain_messages(client, change, text):
    r = client.post("/api/backtests", json={**CFG, **change})
    assert r.status_code == 422 and text in r.json()["detail"]


def test_run_ids_cannot_escape_the_folder(client):
    assert client.get("/api/runs/..%2F..%2Fsecret").status_code == 404
    assert client.get("/api/runs/20240101-000000-abcd").status_code == 404


def test_export_escapes_names():
    r = run(Turtle(), daily([(100, 102, 98, 100)] * 150))
    assert r.stats["final_equity"] == 10_000
    assert "&lt;script&gt;" in export._table(["x"], [["<script>"]])
