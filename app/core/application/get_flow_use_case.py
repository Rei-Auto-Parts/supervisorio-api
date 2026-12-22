from __future__ import annotations

from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from interfaces.adapters.repositories.i_insight_repository import IInsightRepository


class GetFlowUseCase:
    def __init__(self, insight_repository: IInsightRepository) -> None:
        self._insight_repository = insight_repository

    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> tuple[FlowLinkDto, ...]:
        links = self._insight_repository.find_flow(period, selection.machines, selection.mixers)
        return tuple(links)
