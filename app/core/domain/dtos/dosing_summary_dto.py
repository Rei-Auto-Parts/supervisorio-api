from __future__ import annotations

from dataclasses import dataclass

from core.domain.dtos.component_dosing_dto import ComponentDosingDto
from core.domain.dtos.period_dto import PeriodDto


@dataclass(frozen=True)
class DosingSummaryDto:
    period: PeriodDto
    previous_period: PeriodDto
    current: tuple[ComponentDosingDto, ...]
    previous: tuple[ComponentDosingDto, ...]
