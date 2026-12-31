"""Run real backtests through the local API and print the results. Needs the engine running on port 8010."""

from __future__ import annotations

import sys
import time

import httpx

API = httpx.Client(base_url="http://127.0.0.1:8010/api", timeout=120)
BASE = {"strategy": "revelio-turtle", "timeframe": "1d", "markets": ["US500", "USTEC", "XAUUSD", "XAGUSD", "BTCUSD"],
        "start": "2016-01-01", "end": "2026-10-20", "capital": 100_000, "broker": "pepperstone"}


def wait(job: str) -> dict:
    t = time.time()
    while True:
        j = API.get(f"/jobs/{job}").json()
        if j["status"] not in ("queued", "running"):
            return {**j, "seconds": round(time.time() - t, 1)}
        time.sleep(0.2)


def backtest(**kw) -> str | None:
    r = API.post("/backtests", json={**BASE, **kw})
    if r.status_code != 202:
        print("REJECTED", r.json())
        return None
    j = wait(r.json()["job"])
    print(f"\n{kw.get('name')}: {j['status']} in {j['seconds']}s {j['error'] or ''}")
    if j["status"] != "done":
        return None
    d = API.get(f"/runs/{j['result']}").json()
    s = d["summary"]
    print("  ", {k: round(s[k], 2) if isinstance(s[k], float) else s[k] for k in
                 ("final_equity", "cagr_pct", "max_drawdown_pct", "max_intraday_drawdown_pct", "profit_factor", "sharpe", "trades", "win_rate_pct", "swap")})
    print("  ", {g["market"]: g["trades"] for g in s["by_market"]})
    for w in d["warnings"]:
        print("   -", w["level"], w["text"])
    if "prop" in d:
        print("   prop", d["prop"]["check"], {k: v for k, v in d["prop"]["rolling"].items() if k != "rows"})
    return j["result"]


if __name__ == "__main__":
    rid = backtest(name="Video setup, Pepperstone")
    for b in ("icmarkets", "fxpro", "generic"):
        backtest(name=f"Video setup, {b}", broker=b)
    small = backtest(name="10k default", capital=10_000, broker="icmarkets", prop_firm="quanttekel-2step")
    backtest(name="Day trading 1h", timeframe="1h", params={"mode": "day_trading"}, start="2025-03-01", end="2026-12-30", prop_firm="lucid-50k-pro")
    backtest(name="Overnight 1h, same dates", timeframe="1h", start="2025-03-01", end="2026-12-30")
    t = time.time()
    mc = API.post(f"/runs/{small}/montecarlo", json={}).json()
    print("\nMonte Carlo", round(time.time() - t, 1), "s", {k: mc[k] for k in ("final_equity", "max_drawdown_pct", "prob_loss_pct", "actual", "prop")})
    j = wait(API.post(f"/runs/{rid}/walkforward", json={}).json()["job"])
    print("\nWalk-forward", j["status"], j["seconds"], "s", j["error"] or "")
    wf = API.get(f"/runs/{rid}").json()["walk_forward"]
    print(wf["combinations"], "combinations", wf["summary"])
    for f in wf["folds"]:
        print("  ", f["out_start"], f["chosen"], "in", round(f["in"]["return_pct"]), "out", round(f["out"]["return_pct"], 1), "original", round(f["base_out"]["return_pct"], 1))
    sys.exit(0)
