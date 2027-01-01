"""Check paper trading against a normal backtest on recent MT5 prices, without touching the saved sessions.

    python scripts/paper_check.py RUN_ID [RUN_ID ...]

Every report is started as a paper session 15 days ago and catches up to now. Its fills must equal those of a backtest on
the same bars, and each is compared with the broker's real quotes. MetaTrader 5 must be open. It only reads prices, and
the temporary records are deleted at the end.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backtester import paper  # noqa: E402
from backtester.engine import Instrument  # noqa: E402
from backtester.paper import PaperConfig, PaperDesk, PaperStore  # noqa: E402
from backtester.portfolio import Limits, PortfolioEngine, Sleeve  # noqa: E402
from backtester.runs import RunStore  # noqa: E402

DAYS = 15


def check(desk: PaperDesk, report: dict) -> bool:
    sid = desk.open(PaperConfig(run_id=report["id"]), [(report, 1.0)], Limits(), report["name"])
    day = pd.Timestamp(paper.trading_day(time.time_ns()) - DAYS, unit="D") - pd.Timedelta(hours=7)
    desk.store.set(sid, opened=day.tz_localize(paper.NY).value)  # 17:00 New York, when that trading day began
    began = time.perf_counter()
    desk.step(desk.store.session(sid))
    took = time.perf_counter() - began
    print(f"\n{report['name']}")
    if sid not in desk.views:
        print("  did not run:", desk.messages.get(sid) or (desk.store.view(sid) or {}).get("ended"))
        return False
    live, view = desk.live[sid], desk.views[sid]
    run = live.runs[0]
    bars = {s: live.tapes[s, run.timeframe].bars() for s in run.markets}
    fine = paper.finer(run.timeframe)
    detail = {s: live.tapes[s, fine].bars() for s in run.markets} if fine else {}
    costs = {s: Instrument(**i) for s, i in live.parts[0]["instruments"].items()}
    test = PortfolioEngine([Sleeve("test", run, 1.0, bars, costs, detail, True)], capital=live.config["capital"],
                           start_day=paper.trading_day(live.opened), end_day=paper.NEVER)
    test.run()
    key = lambda x: (x["symbol"].split(":")[-1], x["ts"], x["kind"], x["side"], round(x["price"], 6))  # noqa: E731
    own, other = [key(x) for x in live.engine.legs], [key(x) for x in test.legs if x["reason"] != "end_of_test"]
    only_paper, only_test = [x for x in own if x not in other], [x for x in other if x not in own]
    t = time.perf_counter()
    live.replay()
    t, replay = time.perf_counter(), time.perf_counter() - t
    live.look(time.time_ns())
    look = time.perf_counter() - t
    quoted = [x for x in live.booked if x["quote"]]
    print(f"  fills: paper {len(own)}, backtest {len(other)}, only in paper {len(only_paper)}, only in the backtest {len(only_test)}")
    for name, rows in (("paper", only_paper), ("backtest", only_test)):
        for x in rows[:5]:
            print(f"    only in {name}: {x}")
    if quoted:
        average = view["ticks"]["average"]
        print(f"  real quotes found for {len(quoted)} of {len(live.booked)} fills; spread {np.mean([x['quote']['spread'] for x in quoted]):.3f}, "
              f"engine used {np.mean([x['spread'] for x in quoted]):.3f}; worse by {average or 0:.2f} a trade on {view['ticks']['trades']} trades")
    print(f"  first catch-up {took:.1f} s, replay {replay:.2f} s, each look {look:.2f} s")
    return not only_paper and not only_test


def main() -> None:
    folder, runs = Path(tempfile.mkdtemp(prefix="paper-check-")), RunStore()
    try:
        desk = PaperDesk(PaperStore(folder))
        same = [check(desk, runs.load(r)) for r in sys.argv[1:]]
        print(f"\n{sum(same)} of {len(same)} match the backtest on every fill")
    finally:
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    main()
