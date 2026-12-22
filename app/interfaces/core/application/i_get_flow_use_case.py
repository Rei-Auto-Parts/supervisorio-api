from __future__ import annotations

from typing import Protocol

from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IGetFlowUseCase(Protocol):
    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> tuple[FlowLinkDto, ...]:
        """Areia de cada misturador para cada moldadora."""
        ...
