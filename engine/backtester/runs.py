"""Saved runs: an SQLite index plus one folder per run with its report and its own copy of the bars."""

from __future__ import annotations

import json
import math
import re
import secrets
import shutil
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from . import DATA_ROOT, presets
from .bars import Bars

RUN_ID = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{4}$")
CARD = ("final_equity", "net_profit", "return_pct", "cagr_pct", "max_drawdown_pct", "profit_factor", "sharpe", "trades",
        "win_rate_pct", "expectancy_r")


class RunNotFound(KeyError):
    pass


def _config(text: str) -> dict[str, Any]:
    config = json.loads(text)
    return {"config": config, "broker_name": presets.broker(config["broker"])["name"]}


def jsonable(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


class RunStore:
    def __init__(self, root: Path | None = None):
        self.root = Path(root or DATA_ROOT) / "runs"
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = self.root / "index.sqlite"
        with closing(self._conn()) as c, c:
            c.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT NOT NULL, name TEXT NOT NULL, "
                      "strategy TEXT NOT NULL, config TEXT NOT NULL, card TEXT NOT NULL)")

    def _conn(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db, timeout=10)

    def folder(self, run_id: str) -> Path:
        # the id becomes a path, so only the exact generated format is accepted
        if not RUN_ID.match(run_id) or not (self.root / run_id).is_dir():
            raise RunNotFound(run_id)
        return self.root / run_id

    def save(self, config: dict[str, Any], report: dict[str, Any], bars: dict[str, Bars]) -> str:
        now = datetime.now(UTC)
        run_id = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
        tmp = self.root / f".{run_id}"
        tmp.mkdir()
        created = now.isoformat(timespec="seconds")
        bars_name = "daily" if config["timeframe"] == "1d" else config["timeframe"]
        name = config.get("name") or f"{report['strategy']['name']} · {bars_name} · {config['start']} to {config['end']}"
        report = jsonable({**report, "id": run_id, "created": created, "name": name})
        for s, b in bars.items():
            pd.DataFrame({"open": b.open, "high": b.high, "low": b.low, "close": b.close, "volume": b.volume,
                          "spread": b.spread, "ts": b.ts, "day": b.day, "minute": b.minute}).to_parquet(tmp / f"bars_{s}.parquet")
        (tmp / "report.json").write_text(json.dumps(report, allow_nan=False), "utf-8")
        tmp.rename(self.root / run_id)
        card = {k: report["summary"].get(k) for k in CARD}
        if "prop" in report:
            card["prop"] = report["prop"]["check"]["result"]
        with closing(self._conn()) as c, c:
            c.execute("INSERT INTO runs VALUES (?,?,?,?,?,?)",
                      (run_id, created, name, config["strategy"], json.dumps(report["config"]), json.dumps(card)))
        return run_id

    def list(self) -> list[dict[str, Any]]:
        with closing(self._conn()) as c:
            rows = c.execute("SELECT id, created, name, strategy, config, card FROM runs ORDER BY created DESC, id DESC").fetchall()
        return [{"id": r[0], "created": r[1], "name": r[2], "strategy": r[3], **_config(r[4]),
                 "card": json.loads(r[5])} for r in rows]

    def load(self, run_id: str) -> dict[str, Any]:
        report = json.loads((self.folder(run_id) / "report.json").read_text("utf-8"))
        return {**report, "broker_name": presets.broker(report["config"]["broker"])["name"]}

    def load_bars(self, run_id: str, symbol: str, timeframe: str) -> Bars:
        df = pd.read_parquet(self.folder(run_id) / f"bars_{symbol}.parquet")
        cols = {k: df[k].to_numpy() for k in ("ts", "open", "high", "low", "close", "volume", "spread", "day", "minute")}
        return Bars(symbol, timeframe, **cols)

    def rename(self, run_id: str, name: str) -> None:
        path = self.folder(run_id) / "report.json"
        report = json.loads(path.read_text("utf-8"))
        report["name"] = name
        path.write_text(json.dumps(report, allow_nan=False), "utf-8")
        with closing(self._conn()) as c, c:
            c.execute("UPDATE runs SET name = ? WHERE id = ?", (name, run_id))

    def delete(self, run_id: str) -> None:
        folder = self.folder(run_id)
        with closing(self._conn()) as c, c:
            c.execute("DELETE FROM runs WHERE id = ?", (run_id,))
        shutil.rmtree(folder)

    def attach(self, run_id: str, name: str, payload: dict[str, Any]) -> None:
        (self.folder(run_id) / f"{name}.json").write_text(json.dumps(jsonable(payload), allow_nan=False), "utf-8")

    def attachment(self, run_id: str, name: str) -> dict[str, Any] | None:
        path = self.folder(run_id) / f"{name}.json"
        return json.loads(path.read_text("utf-8")) if path.exists() else None

class PortfolioStore:
    """Saved portfolio reports: one folder each, with the report and a small card for the list."""

    def __init__(self, root: Path | None = None):
        self.root = Path(root or DATA_ROOT) / "portfolios"
        self.root.mkdir(parents=True, exist_ok=True)

    def folder(self, portfolio_id: str) -> Path:
        if not RUN_ID.match(portfolio_id) or not (self.root / portfolio_id).is_dir():
            raise RunNotFound(portfolio_id)
        return self.root / portfolio_id

    def save(self, report: dict[str, Any]) -> str:
        now = datetime.now(UTC)
        new = f"{now:%Y%m%d-%H%M%S}-{secrets.token_hex(2)}"
        name = report["config"].get("name") or " + ".join(dict.fromkeys(s["strategy_name"] for s in report["sleeves"]))
        report = jsonable({**report, "id": new, "created": now.isoformat(timespec="seconds"), "name": name[:120]})
        card = {k: report[k] for k in ("id", "created", "name")}
        card.update(start=report["config"]["start"], end=report["config"]["end"], sleeves=[s["name"] for s in report["sleeves"]],
                    card={k: report["summary"].get(k) for k in CARD}, prop=(report["prop"] or {}).get("check", {}).get("result"))
        tmp = self.root / f".{new}"
        tmp.mkdir()
        self._write(tmp / "report.json", report)
        self._write(tmp / "card.json", card)
        tmp.rename(self.root / new)
        return new

    @staticmethod
    def _write(path: Path, value: dict[str, Any]) -> None:
        path.write_text(json.dumps(value, allow_nan=False), "utf-8")

    def list(self) -> list[dict[str, Any]]:
        cards = [p for p in self.root.glob("*/card.json") if RUN_ID.match(p.parent.name)]
        return [json.loads(p.read_text("utf-8")) for p in sorted(cards, key=lambda p: p.parent.name, reverse=True)]

    def load(self, portfolio_id: str) -> dict[str, Any]:
        return json.loads((self.folder(portfolio_id) / "report.json").read_text("utf-8"))

    def rename(self, portfolio_id: str, name: str) -> None:
        for file in ("report.json", "card.json"):
            path = self.folder(portfolio_id) / file
            self._write(path, {**json.loads(path.read_text("utf-8")), "name": name})

    def delete(self, portfolio_id: str) -> None:
        shutil.rmtree(self.folder(portfolio_id))
