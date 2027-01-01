"""Every strategy the dashboard can backtest. Add a module here to make a strategy available."""

from __future__ import annotations

from .base import Param, Strategy
from .fair_pricing import FairPricing
from .jack_po3 import JackPo3
from .krista_levels import KristaLevels
from .lau_scalp import LauScalp
from .markov import Markov
from .nill_zones import NillZones
from .percoco_open import PercocoOpen
from .percoco_scalp import PercocoScalp
from .raschke_breakout import RaschkeBreakout
from .tori_lines import ToriLines
from .turtle import Turtle

STRATEGIES: dict[str, type[Strategy]] = {s.slug: s for s in (Turtle, Markov, FairPricing, PercocoScalp, PercocoOpen, JackPo3, LauScalp, KristaLevels, ToriLines, NillZones,
                                                            RaschkeBreakout)}


def get_strategy(slug: str) -> type[Strategy]:
    try:
        return STRATEGIES[slug]
    except KeyError:
        raise ValueError(f"unknown strategy: {slug}") from None


__all__ = ["STRATEGIES", "Param", "Strategy", "get_strategy"]
