from __future__ import annotations

from typing import Protocol

from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.dtos.recipes_dto import RecipesDto


class IGetRecipesUseCase(Protocol):
    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> RecipesDto:
        """Receitas usadas no periodo e os ajustes feitos nelas."""
        ...
