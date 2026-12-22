from __future__ import annotations

from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_series_dto import ComponentSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetComponentSeriesUseCase(Protocol):
    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, granularity: Granularity | None
    ) -> ComponentSeriesDto:
        """Consumo de cada componente ao longo do tempo."""
        ...
