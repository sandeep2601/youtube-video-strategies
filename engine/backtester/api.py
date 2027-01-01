"""HTTP API for the dashboard. It listens on this computer only and has no login; add one before hosting it."""

from __future__ import annotations

import json
import logging
import threading
import uuid
from collections.abc import AsyncIterator, Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import analytics, export, presets
from .accounts import AccountsConfig, simulate
from .bars import iso_to_day
from .data import MARKETS, SOURCES, YAHOO_LIMITS, BarStore, DataError, mt5_status
from .optimize import OptimizeConfig, RevealConfig, optimize, reveal
from .paper import PaperConfig, PaperDesk, PaperStore
from .portfolio import Limits, PortfolioConfig, run_portfolio
from .runs import PortfolioStore, RunNotFound, RunStore
from .service import RunConfig, chart, load_bars, run_backtest, saved_result, trade_chart
from .strategies import STRATEGIES
from .walkforward import OBJECTIVES, WalkForwardConfig, walk_forward

log = logging.getLogger("backtester")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    paper_desk.start()
    yield
    paper_desk.close()


app = FastAPI(title="Strategy backtester", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
bar_store, run_store, portfolio_store = BarStore(), RunStore(), PortfolioStore()
paper_desk = PaperDesk(PaperStore())


# -------------------------------------------------------------------- errors
def plain(errors: list[dict[str, Any]]) -> str:
    out = []
    for e in errors:
        msg = str(e.get("msg", "")).removeprefix("Value error, ")
        where = [str(x) for x in e.get("loc", ()) if x not in ("body",)]
        out.append(msg if e.get("type") == "value_error" or not where else f"{' '.join(where)}: {msg}")
    return " ".join(dict.fromkeys(out))


@app.exception_handler(RequestValidationError)
async def _invalid(_: Request, e: RequestValidationError):
    return JSONResponse({"detail": plain(list(e.errors()))}, 422)


@app.exception_handler(ValueError)
async def _value(_: Request, e: ValueError):
    return JSONResponse({"detail": str(e)}, 422)


@app.exception_handler(DataError)
async def _data(_: Request, e: DataError):
    return JSONResponse({"detail": str(e)}, 502)


@app.exception_handler(RunNotFound)
async def _missing(_: Request, e: RunNotFound):
    return JSONResponse({"detail": "That report no longer exists."}, 404)


# -------------------------------------------------------------------- background jobs
class Jobs:
    def __init__(self) -> None:
        self.pool = ThreadPoolExecutor(2, thread_name_prefix="job")
        self.items: dict[str, dict[str, Any]] = {}
        self.lock = threading.Lock()

    def start(self, kind: str, work: Callable[[Callable[[float, str], None], Callable[[], bool]], Any]) -> str:
        job_id = uuid.uuid4().hex[:12]
        item = {"id": job_id, "kind": kind, "status": "queued", "progress": 0.0, "message": "Waiting to start", "result": None,
                "error": None, "cancel": False}
        with self.lock:
            for old in [k for k, v in self.items.items() if v["status"] in ("done", "failed", "cancelled")][:-50]:
                del self.items[old]
            self.items[job_id] = item

        def note(p: float, message: str) -> None:
            item.update(progress=round(float(p), 4), message=message)

        def run() -> None:
            if item["cancel"]:
                item["status"] = "cancelled"
                return
            item["status"] = "running"
            try:
                result = work(note, lambda: item["cancel"])
                item.update(status="cancelled" if result is None else "done", result=result, progress=1.0)
            except (DataError, ValueError) as e:
                item.update(status="failed", error=str(e))
            except Exception:
                log.exception("job %s failed", job_id)
                item.update(status="failed", error="Something went wrong in the engine. The details are in its terminal window.")

        self.pool.submit(run)
        return job_id

    def view(self, job_id: str) -> dict[str, Any]:
        item = self.items.get(job_id)
        if item is None:
            raise HTTPException(404, "That job is no longer known. The engine may have restarted.")
        return {k: v for k, v in item.items() if k != "cancel"}


jobs = Jobs()


# -------------------------------------------------------------------- setup information
@app.get("/api/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.get("/api/meta")
def meta() -> dict[str, Any]:
    return {"strategies": [s.schema() for s in STRATEGIES.values()],
            "markets": [{"symbol": m.symbol, "name": m.name, "asset_class": m.asset_class} for m in MARKETS.values()],
            "sources": [{"id": k, "name": v} for k, v in SOURCES.items()],
            "yahoo_days": {k: v[0] for k, v in YAHOO_LIMITS.items()}, "brokers": presets.brokers(), "prop_firms": presets.prop_firms(),
            "prop_accounts": presets.prop_accounts(),
            "objectives": [{"id": k, "name": v} for k, v in OBJECTIVES.items()]}


@app.get("/api/data")
def data() -> list[dict[str, Any]]:
    return bar_store.catalog()


@app.get("/api/mt5")
def mt5() -> dict[str, Any]:
    return mt5_status()


# -------------------------------------------------------------------- runs
@app.post("/api/backtests", status_code=202)
def start_backtest(cfg: RunConfig) -> dict[str, str]:
    return {"job": jobs.start("backtest", lambda note, cancel: run_backtest(cfg, bar_store, run_store, note, cancel))}


@app.get("/api/jobs/{job_id}")
def job(job_id: str) -> dict[str, Any]:
    return jobs.view(job_id)


@app.post("/api/jobs/{job_id}/cancel")
def cancel(job_id: str) -> dict[str, Any]:
    jobs.view(job_id)
    jobs.items[job_id]["cancel"] = True
    return jobs.view(job_id)


@app.get("/api/runs")
def runs() -> list[dict[str, Any]]:
    return run_store.list()


@app.get("/api/runs/{run_id}")
def run(run_id: str) -> dict[str, Any]:
    return {**run_store.load(run_id), "monte_carlo": run_store.attachment(run_id, "montecarlo"),
            "walk_forward": run_store.attachment(run_id, "walkforward")}


def run_data(run_id: str) -> tuple[RunConfig, dict, dict]:
    """A run's settings and its own saved bars, so later tests use exactly the data behind the report."""
    cfg = RunConfig(**run_store.load(run_id)["config"])
    bars = {s: run_store.load_bars(run_id, s, cfg.timeframe) for s in cfg.markets}
    try:
        _, detail = load_bars(cfg, bar_store, lambda p, m: None)
    except DataError:
        detail = {}
    return cfg, bars, detail


class Rename(BaseModel):
    name: str = Field(min_length=1, max_length=120)


@app.patch("/api/runs/{run_id}")
def rename(run_id: str, body: Rename) -> dict[str, bool]:
    run_store.rename(run_id, body.name.strip() or "Untitled run")
    return {"ok": True}


@app.delete("/api/runs/{run_id}")
def delete(run_id: str) -> dict[str, bool]:
    run_store.delete(run_id)
    return {"ok": True}


@app.get("/api/runs/{run_id}/chart")
def run_chart(run_id: str, market: str) -> dict[str, Any]:
    return chart(run_store, run_id, market)


@app.get("/api/runs/{run_id}/trades/{trade_id}/chart")
def run_trade_chart(run_id: str, trade_id: int) -> dict[str, Any]:
    return trade_chart(run_store, run_id, trade_id)


class MonteCarloRequest(BaseModel):
    method: Literal["blocks", "trades", "shuffle"] = "blocks"
    runs: int = Field(10_000, ge=100, le=50_000)
    seed: int = Field(42, ge=0, le=2**31)
    block_days: int = Field(20, ge=1, le=250)
    dd_limit_pct: float = Field(30, gt=0, lt=100)
    extra_cost_pct: float = Field(0, ge=0, le=500)
    skip_pct: float = Field(0, ge=0, le=90)


@app.post("/api/runs/{run_id}/montecarlo")
def montecarlo(run_id: str, body: MonteCarloRequest) -> dict[str, Any]:
    report = run_store.load(run_id)
    out = analytics.monte_carlo(saved_result(report), report["config"]["capital"], **body.model_dump(),
                                rules=report.get("prop", {}).get("rules"))
    run_store.attach(run_id, "montecarlo", out)
    return run_store.attachment(run_id, "montecarlo")


@app.post("/api/runs/{run_id}/walkforward", status_code=202)
def walkforward(run_id: str, body: WalkForwardConfig) -> dict[str, str]:
    run_store.folder(run_id)

    def work(note, cancel):
        cfg, bars, detail = run_data(run_id)
        out = walk_forward(cfg, body, bars, detail, note=note, should_cancel=cancel)
        if out is None:
            return None
        run_store.attach(run_id, "walkforward", out)
        return run_id

    return {"job": jobs.start("walkforward", work)}


# -------------------------------------------------------------------- optimize
def optimize_view(run_id: str) -> dict[str, Any]:
    log_ = run_store.attachment(run_id, "optimize_log") or {"tried": [], "reveals": []}
    return {"result": run_store.attachment(run_id, "optimize"), "tried": len(log_["tried"]), "reveals": log_["reveals"]}


@app.get("/api/runs/{run_id}/optimize")
def optimization(run_id: str) -> dict[str, Any]:
    return optimize_view(run_id)


@app.post("/api/runs/{run_id}/optimize", status_code=202)
def start_optimize(run_id: str, body: OptimizeConfig) -> dict[str, str]:
    run_store.folder(run_id)

    def work(note, cancel):
        cfg, bars, detail = run_data(run_id)
        out = optimize(cfg, body, bars, detail, run_store.attachment(run_id, "optimize_log"), note=note, should_cancel=cancel)
        if out is None:
            return None
        run_store.attach(run_id, "optimize_log", out[1])
        run_store.attach(run_id, "optimize", out[0])
        return run_id

    return {"job": jobs.start("optimize", work)}


@app.post("/api/runs/{run_id}/optimize/reveal", status_code=202)
def start_reveal(run_id: str, body: RevealConfig) -> dict[str, str]:
    result, log_ = run_store.attachment(run_id, "optimize"), run_store.attachment(run_id, "optimize_log")
    if result is None or log_ is None:
        raise ValueError("Search first, then open the hidden period.")

    def work(note, cancel):
        note(0.2, "Testing the hidden period")
        cfg, bars, detail = run_data(run_id)
        run_store.attach(run_id, "optimize_log", reveal(cfg, result, log_, body, bars, detail))
        return run_id

    return {"job": jobs.start("reveal", work)}


# -------------------------------------------------------------------- portfolios
@app.post("/api/portfolios", status_code=202)
def start_portfolio(cfg: PortfolioConfig) -> dict[str, str]:
    for s in cfg.sleeves:
        run_store.folder(s.run_id)

    def work(note, cancel):
        loaded = []
        for i, s in enumerate(cfg.sleeves):
            note(0.05 * i / len(cfg.sleeves), "Loading the reports")
            loaded.append((run_store.load(s.run_id), *run_data(s.run_id)))
        report = run_portfolio(cfg, loaded, note, cancel)
        return None if report is None else portfolio_store.save(report)

    return {"job": jobs.start("portfolio", work)}


@app.get("/api/portfolios")
def portfolios() -> list[dict[str, Any]]:
    return portfolio_store.list()


@app.get("/api/portfolios/{portfolio_id}")
def portfolio(portfolio_id: str) -> dict[str, Any]:
    return portfolio_store.load(portfolio_id)


@app.patch("/api/portfolios/{portfolio_id}")
def rename_portfolio(portfolio_id: str, body: Rename) -> dict[str, bool]:
    portfolio_store.rename(portfolio_id, body.name.strip() or "Untitled portfolio")
    return {"ok": True}


@app.delete("/api/portfolios/{portfolio_id}")
def delete_portfolio(portfolio_id: str) -> dict[str, bool]:
    portfolio_store.delete(portfolio_id)
    return {"ok": True}


# -------------------------------------------------------------------- paper trading
@app.post("/api/paper", status_code=202)
def start_paper(cfg: PaperConfig) -> dict[str, str]:
    if cfg.run_id:
        report = run_store.load(cfg.run_id)
        sources, limits, title = [(report, 1.0)], Limits(), report["name"]
    else:
        saved = portfolio_store.load(cfg.portfolio_id or "")
        sources = [(run_store.load(s["run_id"]), s["share_pct"] / 100) for s in saved["config"]["sleeves"]]
        limits, title = Limits(**saved["config"]["limits"]), saved["name"]
    return {"job": jobs.start("paper", lambda note, cancel: paper_desk.open(cfg, sources, limits, title, note))}


@app.get("/api/paper")
def paper_sessions() -> list[dict[str, Any]]:
    return paper_desk.list()


@app.get("/api/paper/{session}")
def paper_session(session: str) -> dict[str, Any]:
    return paper_desk.show(session)


@app.post("/api/paper/{session}/stop")
def stop_paper(session: str) -> dict[str, bool]:
    paper_desk.stop(session)
    return {"ok": True}


@app.patch("/api/paper/{session}")
def rename_paper(session: str, body: Rename) -> dict[str, bool]:
    paper_desk.store.session(session)
    paper_desk.store.set(session, name=body.name.strip() or "Untitled session")
    return {"ok": True}


@app.delete("/api/paper/{session}")
def delete_paper(session: str) -> dict[str, bool]:
    paper_desk.delete(session)
    return {"ok": True}


# -------------------------------------------------------------------- prop-firm accounts
@app.post("/api/accounts", status_code=202)
def start_accounts(body: AccountsConfig) -> dict[str, str]:
    """Not tied to a run and quick to repeat, so the answer travels in the job instead of being saved."""
    report = run_store.load(body.run_id) if body.run_id else None

    def work(note, cancel):
        out = simulate(body, report, note, cancel)
        return None if out is None else json.dumps(out, allow_nan=False)

    return {"job": jobs.start("accounts", work)}


@app.get("/api/runs/{run_id}/export")
def download(run_id: str, format: Literal["html", "xlsx", "csv"]) -> Response:
    report = run_store.load(run_id)
    mc, wf = run_store.attachment(run_id, "montecarlo"), run_store.attachment(run_id, "walkforward")
    if format == "csv":
        body, kind = "\ufeff" + export.to_csv(report), "text/csv; charset=utf-8"
    elif format == "xlsx":
        body, kind = export.to_xlsx(report, mc, wf), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        body, kind = export.to_html(report, mc, wf), "text/html; charset=utf-8"
    return Response(body, media_type=kind, headers={"Content-Disposition": f'attachment; filename="{report["config"]["strategy"]}-{run_id}.{format}"'})


__all__ = ["app", "iso_to_day"]
