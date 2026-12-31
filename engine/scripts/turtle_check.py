"""Compare the Turtle engine with the video's published backtest, using provisional CFD-like costs."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backtester.analytics import summarize  # noqa: E402
from backtester.bars import day_to_iso, iso_to_day  # noqa: E402
from backtester.data import BarStore  # noqa: E402
from backtester.engine import Engine, Instrument  # noqa: E402
from backtester.strategies.turtle import Turtle  # noqa: E402

COSTS = {
    "US500": Instrument("US500", 1, 0.01, 0.01, 0.01, 0.5, 0, -6.5, 0, 0.3, 100),
    "USTEC": Instrument("USTEC", 1, 0.01, 0.01, 0.01, 1.5, 0, -6.5, 0, 1.0, 100),
    "XAUUSD": Instrument("XAUUSD", 100, 0.01, 0.01, 0.01, 0.2, 3.5, -6.0, 0, 0.1, 100),
    "XAGUSD": Instrument("XAGUSD", 5000, 0.01, 0.01, 0.001, 0.02, 3.5, -6.0, 0, 0.01, 100),
    "BTCUSD": Instrument("BTCUSD", 1, 0.01, 0.01, 0.01, 15, 0, -15.0, 0, 10, 20),
}

if __name__ == "__main__":
    store, start, end = BarStore(), iso_to_day("2016-01-01"), iso_to_day("2026-10-20")
    bars = {s: store.get("yahoo", s, "1d", start - 260, end) for s in COSTS}
    for s, i in COSTS.items():
        i.ref_price = float(bars[s].close[-1])
    for label, inst in (("no costs", {s: Instrument(s, i.contract_size, 1e-6, 1e-6, i.tick_size, leverage=1000) for s, i in COSTS.items()}),
                        ("CFD-like costs", COSTS)):
        r = Engine(Turtle(), bars, inst, capital=100_000, start_day=start, end_day=end).run()
        m = summarize(r, 100_000)
        print(f"\n{label}: " + ", ".join(f"{k}={m[k]:.2f}" for k in ("final_equity", "cagr_pct", "max_drawdown_pct", "profit_factor",
                                                                    "sharpe", "trades", "win_rate_pct", "swap")))
        print({s: sum(t.symbol == s for t in r.trades) for s in COSTS})
        print([(g["market"], round(g["profit_factor"] or 0, 2), round(g["win_rate_pct"]), round(g["expectancy_r"], 2), round(g["avg_days_held"], 1), round(g["net_profit"])) for g in m["by_market"]], dict(r.stats))
        print("yearly", {y["year"]: round(y["return_pct"], 1) for y in m["yearly"]})
    print("\nNasdaq 2026 trades")
    for t in r.trades:
        if t.symbol == "USTEC" and t.entry_day >= iso_to_day("2026-03-01"):
            print(day_to_iso(t.entry_day), round(t.entry_price, 2), "->", day_to_iso(t.exit_day), round(t.exit_price, 2), t.exit_reason, round(t.r, 2))
