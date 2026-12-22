from __future__ import annotations

from typing import Protocol

from core.domain.dtos.consumption_summary_dto import ConsumptionSummaryDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetConsumptionSummaryUseCase(Protocol):
    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> ConsumptionSummaryDto:
        """Totais do periodo e do periodo anterior."""
        ...
