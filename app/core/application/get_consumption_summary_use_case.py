from __future__ import annotations

from core.domain.constants.comparison_constants import MIN_COMPARABLE_DAYS_RATIO
from core.domain.dtos.consumption_summary_dto import ConsumptionSummaryDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.models.period_model import previous_period
from interfaces.adapters.repositories.i_production_repository import IProductionRepository


class GetConsumptionSummaryUseCase:
    def __init__(self, production_repository: IProductionRepository) -> None:
        self._production_repository = production_repository

    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> ConsumptionSummaryDto:
        find = self._production_repository.find_totals
        current = find(period, selection.machines, selection.mixers)
        previous = find(previous_period(period), selection.machines, selection.mixers)
        needed_days = max(1.0, current.active_days * MIN_COMPARABLE_DAYS_RATIO)
        return ConsumptionSummaryDto(current, previous, previous.active_days >= needed_days)
