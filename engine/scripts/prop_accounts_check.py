"""Checks the account simulator a second way and prints the results used in the study.

    .venv\\Scripts\\python.exe scripts\\prop_accounts_check.py            # independent check, then the win-rate table
    .venv\\Scripts\\python.exe scripts\\prop_accounts_check.py RUN_ID ...  # the same methods on saved reports

The check is a plain loop over one account holder at a time, written from the rules and sharing no code with the simulator.
"""

import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from backtester import presets  # noqa: E402
from backtester.accounts import AccountsConfig, Model, Plan, Terms, simulate  # noqa: E402
from backtester.runs import RunStore  # noqa: E402


def plain(terms, plan, eval_risk, win, reward, trade_days, rng):
    """One year of one trader. Returns fees, payouts with refunds, and the number of funded accounts."""
    cash, fees, income, funded_count, ready = plan["budget"], 0.0, 0.0, 0, 0
    evals, slots = [], [None] * plan["accounts"]
    for day in range(plan["weeks"] * 5):
        week, weekday = divmod(day, 5)
        date = week * 7 + weekday
        for i, a in enumerate(slots):
            if a is None and ready:
                ready -= 1
                funded_count += 1
                slots[i] = {"b": 0.0, "since": date, "first": True, "wait": False, "rest": 0, "good": 0}
        if len(evals) + ready < plan["pipeline"] and cash >= terms["fee"]:
            cash -= terms["fee"]
            fees += terms["fee"]
            evals.append({"b": 0.0, "phase": 0, "days": 0, "hit": False})
        r = None
        if weekday in trade_days:
            r = reward if rng.random() < win else -1.0
        for i, a in enumerate(slots):
            if a is None:
                continue
            playing = not plan["stagger"] or (week >= i and (week - i) % (plan["on_weeks"] + plan["off_weeks"]) < plan["on_weeks"])
            move = 0.0
            if r is not None and playing and not a["wait"] and day >= a["rest"]:
                move = plan["funded_risk_pct"] * r
                a["b"] += move
                if a["b"] <= -terms["max_loss_pct"] + 1e-9 or move <= -terms["daily_loss_pct"] + 1e-9:
                    slots[i] = None
                    continue
                if plan["drop_pct"] and a["b"] <= -plan["drop_pct"] + 1e-9:
                    slots[i] = None
                    continue
            if move > 0 and move >= terms["good_day_pct"] - 1e-9:
                a["good"] += 1
            if a["b"] >= plan["payout_pct"] - 1e-9 and a["good"] >= terms["good_days"]:
                a["wait"] = True
            if a["wait"] and date - a["since"] >= (terms["first_payout_days"] if a["first"] else terms["payout_days"]):
                money = min(a["b"], terms["payout_cap_pct"] or 1e9) / 100 * terms["size"] * terms["split_pct"] / 100
                if a["first"] and terms["fee_refund"]:
                    money += terms["fee"]
                cash += money
                income += money
                a.update(b=0.0, since=date, first=False, wait=False, rest=day + 1 + 5 * plan["rest_weeks"], good=0)
        left = []
        for e in evals:
            if r is not None and not e["hit"]:
                e["b"] += eval_risk * r
                if e["b"] <= -terms["max_loss_pct"] + 1e-9 or eval_risk * r <= -terms["daily_loss_pct"] + 1e-9:
                    continue
                e["hit"] = e["b"] >= terms["targets_pct"][e["phase"]] - 1e-9
            e["days"] += 1
            if e["hit"] and e["days"] >= terms["min_days"]:
                if e["phase"] == len(terms["targets_pct"]) - 1:
                    ready += 1
                    continue
                e.update(b=0.0, phase=e["phase"] + 1, days=0, hit=False)
            left.append(e)
        evals = left
    return fees, income, funded_count


def check():
    print("Independent check: average fees, income and funded accounts per year, simulator against a plain loop")
    for firm in presets.prop_accounts():
        terms = firm["terms"]
        risk = round(0.9 * terms["daily_loss_pct"], 2)
        plan = Plan(weeks=52, budget=5000)
        cfg = AccountsConfig(terms=Terms(**terms), plan=plan, model=Model(win_rate_pct=25, reward=3, trades_per_week=4), paths=10_000)
        cfg.bullet.risk_pct = risk
        out = simulate(cfg)["accounts"]
        rng = random.Random(7)
        for key, kind in (("door", plan.model_dump()), ("keep", {**plan.model_dump(), "drop_pct": None})):
            rows = [plain(terms, kind, risk, 0.25, 3.0, {0, 1, 2, 3}, rng) for _ in range(6000)]
            sim = next(a for a in out if a["key"] == key)
            ours = (sim["fees"], sim["paid"] + sim["refunds"], sim["funded"])
            cells = []
            for i, name in enumerate(("fees", "income", "funded")):
                col = [x[i] for x in rows]
                error = 2 * statistics.stdev(col) / len(col) ** 0.5
                cells.append(f"{name} {ours[i]:,.2f} / {statistics.mean(col):,.2f} ±{error:,.2f}")
            print(f"  {firm['firm']:<13}{key:<6}" + "   ".join(cells))


def show(title, out):
    t = out["trader"]
    print(f"\n{title}: {t['expectancy_r']:+.3f}R a trade, {t['win_rate_pct']:.0f}% wins, {t['trades_per_week']:.1f} trades a week")
    for e in out["evaluations"]:
        days = "-" if e["median_days"] is None else f"{e['median_days']:.0f}"
        fee = "-" if e["fee_per_funded"] is None else f"${e['fee_per_funded']:,.0f}"
        print(f"  {e['key']:<9} phase 1 {e['phase1_pct']:5.1f}%  both {e['pass_pct']:5.1f}%  undecided {e['open_pct']:4.1f}%  days {days:>4}  fee per funded {fee}")
    for a in out["accounts"]:
        n = a["net"]
        print(f"  {a['key']:<9} net {n['mean']:>9,.0f} ±{a['margin']:<6,.0f} middle {n['p50']:>9,.0f}  5% {n['p5']:>8,.0f}  95% {n['p95']:>9,.0f}  "
              f"loses {a['loss_pct']:4.0f}%  fees {a['fees']:>7,.0f}  payouts {a['payouts']:5.1f} = {a['paid']:>8,.0f}")


if __name__ == "__main__":
    firms = {f["id"]: f for f in presets.prop_accounts()}
    began = time.time()
    if len(sys.argv) > 1:
        store = RunStore()
        for run_id in sys.argv[1:]:
            report = store.load(run_id)
            win = simulate(AccountsConfig(paths=100, plan=Plan(weeks=4)), report)["trader"]["average_win_r"]
            for firm in firms.values():
                cfg = AccountsConfig(terms=Terms(**firm["terms"]))
                cfg.bullet.risk_pct, cfg.bullet.full_win_r = round(0.9 * firm["terms"]["daily_loss_pct"], 2), win
                show(f"{report['name']} at {firm['firm']}", simulate(cfg, report))
    else:
        check()
        for firm in firms.values():
            for win in (20, 25, 30, 40):
                cfg = AccountsConfig(terms=Terms(**firm["terms"]), model=Model(win_rate_pct=win))
                cfg.bullet.risk_pct = round(0.9 * firm["terms"]["daily_loss_pct"], 2)
                show(f"{win}% wins at 1:3, {firm['firm']}", simulate(cfg))
    print(f"\n{time.time() - began:.0f} s")
