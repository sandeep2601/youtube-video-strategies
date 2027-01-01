"""Dates a strategy can know in advance: scheduled 8:30 a.m. news and New York Stock Exchange holidays."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)

from .bars import iso_to_day
from .presets import HERE


class _Exchange(AbstractHolidayCalendar):
    rules = [
        Holiday("New Year's Day", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence Day", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Christmas Day", month=12, day=25, observance=nearest_workday),
    ]


@lru_cache
def exchange_holidays() -> frozenset[int]:
    """Weekdays on which the U.S. stock market stays shut, as day numbers."""
    dates = _Exchange().holidays(pd.Timestamp("2000-01-01"), pd.Timestamp("2035-12-31"))
    return frozenset(iso_to_day(d.isoformat()) for d in dates)


@lru_cache
def _news() -> dict[str, Any]:
    return json.loads((HERE / "us_news.json").read_text("utf-8"))


@lru_cache
def news_days() -> frozenset[int]:
    """Days with a jobs, CPI or PPI report at 8:30 a.m. New York."""
    n = _news()
    return frozenset(iso_to_day(d) for kind in ("jobs", "cpi", "ppi") for d in n[kind])


@lru_cache
def fed_days() -> frozenset[int]:
    """Days on which the Federal Reserve announces its rate decision, at 2:00 p.m. New York."""
    return frozenset(iso_to_day(d) for d in _news()["fed"])


def news_coverage() -> tuple[int, int]:
    n = _news()
    return iso_to_day(n["from"]), iso_to_day(n["to"])
