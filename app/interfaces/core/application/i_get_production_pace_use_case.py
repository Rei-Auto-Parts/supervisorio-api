from __future__ import annotations

from typing import Protocol

from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.production_pace_dto import ProductionPaceDto


class IGetProductionPaceUseCase(Protocol):
    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> ProductionPaceDto:
        """Ritmo por hora e intervalos sem molde."""
        ...
