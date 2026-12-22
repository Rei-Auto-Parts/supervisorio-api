from __future__ import annotations

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_series_dto import ComponentPointDto, ComponentSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.models.bucket_model import choose_granularity, list_buckets
from interfaces.adapters.repositories.i_insight_repository import IInsightRepository


class GetComponentSeriesUseCase:
    def __init__(self, insight_repository: IInsightRepository) -> None:
        self._insight_repository = insight_repository

    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, granularity: Granularity | None
    ) -> ComponentSeriesDto:
        chosen = granularity or choose_granularity(period)
        buckets = list_buckets(period, chosen)
        found = self._insight_repository.find_component_points(
            period, chosen, selection.machines, selection.mixers
        )
        by_key = {(point.bucket, point.machine, point.component): point for point in found}
        machines = list(dict.fromkeys(point.machine for point in found))
        components = list(dict.fromkeys(point.component for point in found))
        return ComponentSeriesDto(
            chosen,
            tuple(
                by_key.get(
                    (bucket, machine, component), ComponentPointDto(bucket, machine, component, 0)
                )
                for bucket in buckets
                for machine in machines
                for component in components
            ),
        )
