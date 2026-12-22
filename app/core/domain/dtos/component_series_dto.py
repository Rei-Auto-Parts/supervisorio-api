from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from core.domain.constants.granularity_constants import Granularity


@dataclass(frozen=True)
class ComponentPointDto:
    bucket: date
    machine: str
    component: str
    total: float


@dataclass(frozen=True)
class ComponentSeriesDto:
    granularity: Granularity
    points: tuple[ComponentPointDto, ...]
