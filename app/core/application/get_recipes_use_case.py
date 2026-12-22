from __future__ import annotations

from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.recipes_dto import RecipesDto
from interfaces.adapters.repositories.i_insight_repository import IInsightRepository


class GetRecipesUseCase:
    def __init__(self, insight_repository: IInsightRepository) -> None:
        self._insight_repository = insight_repository

    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> RecipesDto:
        return self._insight_repository.find_recipes(period, selection.machines, selection.mixers)
