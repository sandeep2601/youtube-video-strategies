"""Account methods checked against numbers worked out by hand, and against the sheet shown in the Golden Bullet video."""

import numpy as np
import pytest

from backtester import presets
from backtester.accounts import (AccountsConfig, Evaluations, Model, Plan, Sizing, Terms, challenge, ladder, model_weeks, report_grid,
                                 report_weeks, revolve, simulate)

TERMS = Terms(fee=500, targets_pct=[8, 5], daily_loss_pct=5, max_loss_pct=10, min_days=1, split_pct=80, first_payout_days=0,
              payout_days=0, fee_refund=False)
NO = np.nan


def script(*days, paths=1):
    """One trade list per trading day; days after the script have no trades."""
    width = max(len(d) for d in days)

    def week(w):
        out = np.full((paths, 5, width), NO)
        for d in range(5):
            if w * 5 + d < len(days):
                out[:, d, : len(days[w * 5 + d])] = days[w * 5 + d]
        return out

    return week


def days(e, *results):
    return [[bool(x[0, 0]) for x in e.day(np.array([r], float))] for r in results]


def start(sizing, terms=TERMS):
    e = Evaluations((1, 1), terms, sizing)
    e.open(np.ones((1, 1), bool))
    return e


# ------------------------------------------------------------------------------------------------------ Golden Bullet
def test_ladder_matches_the_sheet_in_the_video():
    rows = ladder(TERMS, Sizing(full_win_r=4, risk_pct=4.5))
    assert [round(r["risk"]) for r in rows] == [2000, 2500, 3125, 3906]
    assert all(r["after_win"] == pytest.approx(108_000) for r in rows)
    # his sheet kept calculating here; the 10% limit ends the account on the fourth loss
    assert [r["fails"] for r in rows] == [False, False, False, True]
    assert rows[-1]["after_loss"] == pytest.approx(88_469, abs=1)


def test_first_trade_for_his_split_target_and_for_two_wins():
    assert ladder(TERMS, Sizing(full_win_r=6.5))[0]["risk"] == pytest.approx(1231, abs=1)
    half = Terms(size=50_000)
    assert ladder(half, Sizing(full_win_r=2.25, wins_to_pass=2))[0]["risk"] == pytest.approx(889, abs=1)


def test_risk_stops_at_the_chosen_maximum():
    row = ladder(TERMS, Sizing(full_win_r=1, risk_pct=4.5))[0]
    assert row["risk"] == pytest.approx(4500) and row["limited"]
    assert row["after_win"] == pytest.approx(104_500)


def test_a_trade_at_the_daily_limit_fails_the_account():
    rows = ladder(TERMS, Sizing(full_win_r=1, risk_pct=6))
    assert len(rows) == 1 and rows[0]["fails"]


def test_one_win_after_two_losses_passes_each_phase():
    e = start(Sizing(full_win_r=4))
    assert days(e, [-1], [-1]) == [[False] * 3] * 2
    assert e.balance[0, 0] == pytest.approx(-4.5)
    days(e, [4])
    assert e.phase[0, 0] == 1 and e.balance[0, 0] == 0
    assert days(e, [4])[0][0]


def test_second_win_is_sized_on_what_is_left():
    e = start(Sizing(full_win_r=2, wins_to_pass=2))
    days(e, [2])  # 8 / (2 x 2) = 2% risk, +4%
    assert e.balance[0, 0] == pytest.approx(4)
    days(e, [-1])  # one win left: 4 / 2 = 2% risk
    assert e.balance[0, 0] == pytest.approx(2)


def test_minimum_days_delay_the_pass_without_more_trades():
    e = start(Sizing(full_win_r=4), TERMS.model_copy(update={"targets_pct": [8.0], "min_days": 3}))
    out = days(e, [4], [-1], [-1])
    assert [o[0] for o in out] == [False, False, True]
    assert e.trades[0, 0] == 1


def test_no_second_trade_when_its_loss_would_reach_the_daily_limit():
    e = start(Sizing(kind="fixed", risk_pct=2.5))
    assert days(e, [-1, -1]) == [[False] * 3]
    assert e.balance[0, 0] == pytest.approx(-2.5) and e.trades[0, 0] == 1
    days(e, [-1])  # the next day starts with a fresh daily limit
    assert e.balance[0, 0] == pytest.approx(-5)


def test_daily_limit_counts_the_losses_of_one_day_together():
    e = start(Sizing(kind="fixed", risk_pct=2))
    passed, failed, daily = days(e, [-1, -1.5])[0]  # the second loss gapped past its stop: -2% - 3% = -5%
    assert failed and daily and not passed


def test_maximum_loss_fails_at_the_limit():
    e = start(Sizing(kind="fixed", risk_pct=2.5))
    assert [o[1] for o in days(e, [-1], [-1], [-1], [-1])] == [False, False, False, True]


def test_pass_rate_of_a_trader_without_an_edge():
    # 1:4 with a 20% win rate: four tries per phase before the 10% limit, so 1 - 0.8^4 passes phase 1. Phase 2 starts at
    # 1.25% risk and survives losses of 1.25, 1.5625, 1.953, 2.441 (7.2% together); the fifth one passes 10%.
    out = challenge(model_weeks(Model(win_rate_pct=20, reward=4), 20_000, 1), TERMS, Sizing(full_win_r=4), 20_000)
    first, second = 1 - 0.8**4, 1 - 0.8**5
    assert out["phase1_pct"] == pytest.approx(100 * first, abs=1.1)
    assert out["pass_pct"] == pytest.approx(100 * first * second, abs=1.1)
    assert out["open_pct"] == 0
    assert out["fee_per_funded"] == pytest.approx(500 / (out["pass_pct"] / 100))


# ------------------------------------------------------------------------------------------------------ Revolving Door
ONE = {"accounts": 1, "pipeline": 1, "stagger": False, "rest_weeks": 0, "drop_pct": None, "funded_risk_pct": 1, "budget": 500, "weeks": 4}
FAST = Sizing(kind="fixed", risk_pct=4)
PASS = ([3], [3])  # +12% twice: funded from the third day


def test_payout_at_three_percent_reaches_the_cash():
    out = revolve(script(*PASS, [3]), TERMS, FAST, Plan(**ONE), 1)
    assert out["bought"] == 2  # the payout pays for the next evaluation, which then sees no trades
    assert out["paid"] == pytest.approx(0.03 * 100_000 * 0.8)
    assert out["net"]["mean"] == pytest.approx(out["paid"] - out["fees"])
    assert out["payouts"] == 1


def test_an_empty_budget_buys_nothing_more():
    out = revolve(script([-1], [-1], [-1]), TERMS, FAST, Plan(**ONE), 1)
    assert (out["bought"], out["funded"], out["fees"]) == (1, 0, 500)
    assert out["net"]["mean"] == -500 and out["loss_pct"] == 100 and out["broke_pct"] == 100
    assert out["out_of_pocket"]["p50"] == 500


def test_fee_comes_back_with_the_first_payout_only():
    terms = TERMS.model_copy(update={"fee_refund": True})
    out = revolve(script(*PASS, [3], [3]), terms, FAST, Plan(**ONE), 1)
    assert out["payouts"] == 2 and out["refunds"] == 500


def test_payout_waits_for_the_cycle_and_the_account_stops_trading():
    terms = TERMS.model_copy(update={"first_payout_days": 14})
    out = revolve(script(*PASS, [3], [-1], [-1]), terms, FAST, Plan(**ONE), 1)
    assert out["paid"] == pytest.approx(2400)  # the two losses came while it waited


def test_payout_is_cut_at_the_firm_limit():
    terms = TERMS.model_copy(update={"payout_cap_pct": 5.0})
    out = revolve(script(*PASS, [7]), terms, FAST, Plan(**ONE), 1)
    assert out["paid"] == pytest.approx(0.05 * 100_000 * 0.8)


def test_profitable_days_are_needed_before_a_payout():
    terms = TERMS.model_copy(update={"good_days": 2, "good_day_pct": 0.5})
    assert revolve(script(*PASS, [3]), terms, FAST, Plan(**ONE), 1)["payouts"] == 0
    out = revolve(script(*PASS, [3], [1]), terms, FAST, Plan(**ONE), 1)
    assert out["paid"] == pytest.approx(0.04 * 100_000 * 0.8)


def test_a_dropped_account_is_counted_apart_from_a_lost_one():
    out = revolve(script(*PASS, [-1], [-1]), TERMS, FAST, Plan(**{**ONE, "drop_pct": 2}), 1)
    assert (out["dropped"], out["lost"]) == (1, 0)
    out = revolve(script(*PASS, [-5]), TERMS, FAST, Plan(**ONE), 1)
    assert (out["dropped"], out["lost"]) == (0, 1)


def test_staggered_account_rests_in_its_week_off():
    # funded from Wednesday of week 1; one week on and one week off, so the win in week 2 is missed and the one in week 3 counts
    plan = {**ONE, "stagger": True, "on_weeks": 1, "off_weeks": 1}
    idle = [NO]
    assert revolve(script(*PASS, idle, idle, idle, [3]), TERMS, FAST, Plan(**plan), 1)["payouts"] == 0
    assert revolve(script(*PASS, *[idle] * 8, [3]), TERMS, FAST, Plan(**plan), 1)["payouts"] == 1


def test_later_accounts_start_a_week_apart():
    week = script([3], [3], [NO], [3], paths=1)
    plan = {**ONE, "accounts": 2, "pipeline": 2, "budget": 1000}
    together = revolve(week, TERMS.model_copy(update={"targets_pct": [8.0]}), FAST, Plan(**plan), 1)
    apart = revolve(week, TERMS.model_copy(update={"targets_pct": [8.0]}), FAST, Plan(**{**plan, "stagger": True}), 1)
    assert together["payouts"] > apart["payouts"]


# ------------------------------------------------------------------------------------------------------ trade sources
def test_model_spreads_trades_and_charges_costs():
    week = model_weeks(Model(win_rate_pct=100, reward=3, trades_per_week=7, cost_r=0.1), 2, 1)(0)
    assert (~np.isnan(week[0])).sum(axis=1).tolist() == [2, 1, 2, 1, 1]
    assert np.nanmax(week) == pytest.approx(2.9) and np.nanmin(week) == pytest.approx(2.9)
    assert Model(win_rate_pct=25, reward=3).expectancy == 0


def report(times, r=1.0, timeframe="15m"):
    ts = [int(np.datetime64(t, "ns").astype("int64")) for t in times]
    d = [int(np.datetime64(t[:10], "D").astype("int64")) for t in (times[0], times[-1])]
    return {"name": "Test", "config": {"timeframe": timeframe}, "equity": {"day": d}, "trades": [{"r": r, "exit_ts": t} for t in ts]}


def test_report_trades_land_on_their_new_york_trading_day():
    filler = [f"2024-01-{d:02d}T15:00:00" for d in (8, 9, 10, 11, 12)] * 6
    # Sunday 18:30 New York belongs to Monday; Saturday counts on the next Monday
    grid, facts = report_grid(report(["2024-01-07T23:30:00", "2024-01-13T15:00:00", *filler, "2024-01-15T15:00:00"]))
    counts = (~np.isnan(grid)).sum(axis=2)
    assert counts.tolist() == [[7, 6, 6, 6, 6], [2, 0, 0, 0, 0]]
    assert facts["trades"] == 33 and facts["expectancy_r"] == 1


def test_report_without_stops_is_refused():
    bad = report(["2024-01-08T15:00:00"] * 40)
    for t in bad["trades"][:20]:
        t["r"] = None
    with pytest.raises(ValueError, match="at least 30 trades with a stop"):
        report_grid(bad)


def test_report_weeks_keep_neighbouring_weeks_together():
    grid = np.arange(20, dtype=float)[:, None, None] * np.ones((1, 5, 1))
    week = report_weeks(grid, 50, 3, block=4)
    a = np.stack([week(w)[:, 0, 0] for w in range(4)])
    assert np.all((np.diff(a, axis=0) == 1) | (np.diff(a, axis=0) == -19))


# ------------------------------------------------------------------------------------------------------ the whole page
def test_simulate_returns_every_method_and_repeats():
    cfg = AccountsConfig(paths=200, plan=Plan(weeks=12))
    a, b = simulate(cfg), simulate(cfg)
    assert a == b
    assert [e["key"] for e in a["evaluations"]] == ["bullet", "large", "small"]
    assert [e["key"] for e in a["accounts"]] == ["door", "together", "keep", "steady", "single"]
    for m in a["accounts"]:
        assert m["net"]["mean"] == pytest.approx(m["paid"] + m["refunds"] - m["fees"])
        assert len(m["fan"]["p50"]) == 13 and m["fan"]["p50"][0] == 0
    assert a["no_edge_pct"] == pytest.approx(100 * (10 / 18) * (10 / 15))


def test_cancelling_returns_nothing():
    assert simulate(AccountsConfig(paths=100), cancelled=lambda: True) is None


def test_presets_are_valid_terms():
    for firm in presets.prop_accounts():
        Terms(**firm["terms"])
        assert firm["sources"] and firm["bullet_rule"] and firm["door_rule"]


def test_the_page_can_start_a_simulation(monkeypatch):
    from fastapi.testclient import TestClient

    from backtester import api
    monkeypatch.setattr(api, "simulate", lambda *_: {"ok": 1})
    c = TestClient(api.app)
    firm = presets.prop_accounts()[0]
    job = c.post("/api/accounts", json={"run_id": None, "terms": firm["terms"]})
    assert job.status_code == 202, job.text
