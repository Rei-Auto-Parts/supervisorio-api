from __future__ import annotations

from typing import Protocol

from core.domain.dtos.dosing_summary_dto import DosingSummaryDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetDosingSummaryUseCase(Protocol):
    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> DosingSummaryDto:
        """Dosagem por componente no periodo e no periodo anterior."""
        ...
