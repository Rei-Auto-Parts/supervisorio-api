from __future__ import annotations

from dataclasses import dataclass

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.dosing_point_dto import DosingPointDto


@dataclass(frozen=True)
class DosingSeriesDto:
    granularity: Granularity
    points: tuple[DosingPointDto, ...]
