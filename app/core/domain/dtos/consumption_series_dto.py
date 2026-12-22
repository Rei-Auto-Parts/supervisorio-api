from __future__ import annotations

from dataclasses import dataclass

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto


@dataclass(frozen=True)
class ConsumptionSeriesDto:
    granularity: Granularity
    points: tuple[ConsumptionPointDto, ...]
