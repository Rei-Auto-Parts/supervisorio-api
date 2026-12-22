from __future__ import annotations

from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.consumption_series_dto import ConsumptionSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetConsumptionSeriesUseCase(Protocol):
    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, granularity: Granularity | None
    ) -> ConsumptionSeriesDto:
        """`granularity` nula deixa a escolha com o tamanho do periodo."""
        ...
