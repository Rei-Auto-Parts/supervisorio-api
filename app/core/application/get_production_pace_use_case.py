from __future__ import annotations

from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.production_pace_dto import ProductionPaceDto
from interfaces.adapters.repositories.i_insight_repository import IInsightRepository


class GetProductionPaceUseCase:
    def __init__(self, insight_repository: IInsightRepository) -> None:
        self._insight_repository = insight_repository

    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> ProductionPaceDto:
        return self._insight_repository.find_pace(period, selection.machines)
