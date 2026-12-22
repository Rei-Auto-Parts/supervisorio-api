from __future__ import annotations

from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.dosing_series_dto import DosingSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetDosingSeriesUseCase(Protocol):
    def execute(
        self,
        period: PeriodDto,
        selection: ProductionFilterDto,
        component: str,
        granularity: Granularity | None,
    ) -> DosingSeriesDto:
        """Levanta `ComponentNotFoundError` para componente desconhecido."""
        ...
