"""Compare the Markov strategy with the published close-to-close test on real prices, then add costs step by step.

Run from the engine folder: python -m scripts.markov_check
"""

import numpy as np

from backtester import analytics
from backtester.bars import iso_to_day
from backtester.data import BarStore
from backtester.service import RunConfig, instruments, load_bars, make_engine
from backtester.strategies.markov import regime_signal

FREE = {"spread": 0, "slippage": 0, "commission_per_lot_side": 0, "swap_long_pct": 0, "swap_short_pct": 0}


def published(close, day, start, end):
    """Sign of the signal at each close, times the next close-to-close return, every calendar row weighted alike."""
    pos = np.sign(regime_signal(close, 20, 5.0, 252))[:-1]
    ret = close[1:] / close[:-1] - 1
    keep = ~np.isnan(pos) & (day[:-1] >= start) & (day[1:] <= end)
    r = pos[keep] * ret[keep]
    eq = np.cumprod(1 + r)
    dd = (1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]).max() * 100
    return r.mean() / r.std(ddof=1) * np.sqrt(252), dd, (eq[-1] - 1) * 100


def show(label, cfg):
    bars, detail = load_bars(cfg, BarStore(), lambda p, m: None)
    r = make_engine(cfg, bars, detail, instruments(cfg, bars)).run()
    s = analytics.summarize(r, cfg.capital)
    print(f"  {label:<34} final {s['final_equity']:>12,.0f}  yearly {s['cagr_pct'] or 0:7.1f}%  drawdown {s['max_drawdown_pct']:5.1f}%  "
          f"Sharpe {s['sharpe'] or 0:5.2f}  trades {s['trades']:>3}  swap {s['swap']:>10,.0f}  stats {({k: v for k, v in r.stats.items() if k in ('TOO_SMALL', 'margin_rejections', 'margin_stop_outs')})}")
    return bars


if __name__ == "__main__":
    base = {"strategy": "markov-regime", "timeframe": "1d", "start": "2016-12-31", "end": "2026-12-30", "capital": 100_000,
            "broker": "icmarkets"}
    for markets in (["US500"], ["BTCUSD"], ["US500", "BTCUSD"]):
        print(", ".join(markets))
        free = {m: {**FREE, "min_lot": 1e-6, "lot_step": 1e-6} for m in markets}
        bars = show("no costs, resized at 5%", RunConfig(**base, markets=markets, costs=free, params={"resize_pct": 5}))
        if len(markets) == 1:
            b = bars[markets[0]]
            sharpe, dd, total = published(b.close, b.day, iso_to_day(base["start"]) - 1, iso_to_day(base["end"]))
            print(f"  published method, close to close   total {total:.1f}%  drawdown {dd:.1f}%  Sharpe (252 rows) {sharpe:.2f}")
        show("no costs", RunConfig(**base, markets=markets, costs=free))
        show("no swap", RunConfig(**base, markets=markets, costs={m: {"swap_long_pct": 0, "swap_short_pct": 0} for m in markets}))
        show("all IC Markets costs", RunConfig(**base, markets=markets))
        for name, p in (("scaled by the signal", {"sizing": "signal"}), ("long only", {"direction": "long"}),
                        ("hidden check", {"confirm": "agree"})):
            show(name + ", all costs", RunConfig(**base, markets=markets, params=p))
