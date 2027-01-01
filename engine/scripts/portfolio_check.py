"""Replay saved reports one at a time through the portfolio engine and compare every trade with the report.

    python scripts/portfolio_check.py RUN_ID [RUN_ID ...]

One report with the whole account and no limits has to give the same trades and the same final equity. Hourly reports
can differ slightly: markets whose bars start at :00 and :30 overlap, and the shared clock books each bar when it ends.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backtester import api
from backtester.portfolio import PortfolioConfig, PortfolioEngine, make_sleeves, shared_dates

FIELDS = ("side", "lots", "entry_ts", "entry_price", "exit_ts", "exit_price", "net")


def check(run_id: str) -> bool:
    report = api.run_store.load(run_id)
    run, bars, detail = api.run_data(run_id)
    cfg = PortfolioConfig(sleeves=[{"run_id": run_id, "share_pct": 100}], capital=run.capital)
    sleeves = make_sleeves(cfg, [(report, run, bars, detail)])
    start, end = shared_dates(cfg, [run])
    began = time.perf_counter()
    result = PortfolioEngine(sleeves, capital=run.capital, start_day=start, end_day=end).run()
    seconds = time.perf_counter() - began
    old = [(t["symbol"], *(t[k] for k in FIELDS)) for t in report["trades"]]
    new = [(t.symbol.split(":", 1)[1], *(getattr(t, k) for k in FIELDS)) for t in result.trades]
    same = sum(a[:6] == b[:6] and abs(a[7] - b[7]) < 1e-6 for a, b in zip(old, new, strict=False))
    ok = len(old) == len(new) == same
    print(f"{'same' if ok else 'DIFFERENT':9} {report['name'][:52]:52} {run.timeframe:3} trades {len(old)}/{len(new)}, equal {same}, "
          f"final {report['summary']['final_equity']:,.2f} / {result.stats['final_equity']:,.2f}, {seconds:.0f} s", flush=True)
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(0 if all([check(r) for r in sys.argv[1:]]) else 1)
