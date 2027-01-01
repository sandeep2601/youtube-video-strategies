"""Broker cost presets and prop-firm rule presets. Edit the JSON files to change them; the dashboard can override any
value for a single run."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent


@lru_cache
def brokers() -> list[dict[str, Any]]:
    return json.loads((HERE / "brokers.json").read_text("utf-8"))


@lru_cache
def prop_firms() -> list[dict[str, Any]]:
    firms = json.loads((HERE / "propfirms.json").read_text("utf-8"))
    for f in firms:
        # both futures firms pause trading for the day at the daily limit; the account survives
        f["rules"].setdefault("daily_loss_action", "pause" if f["market"] == "futures" else "fail")
    return firms


@lru_cache
def prop_accounts() -> list[dict[str, Any]]:
    """Whole-account terms (fee, every phase, payouts) for the account simulator. `prop_firms` holds phase 1 rules only."""
    return json.loads((HERE / "propaccounts.json").read_text("utf-8"))


def broker(broker_id: str) -> dict[str, Any]:
    for b in brokers():
        if b["id"] == broker_id:
            return b
    raise ValueError(f"unknown broker preset: {broker_id}")


def prop_firm(firm_id: str) -> dict[str, Any]:
    for f in prop_firms():
        if f["id"] == firm_id:
            return f
    raise ValueError(f"unknown prop-firm preset: {firm_id}")
