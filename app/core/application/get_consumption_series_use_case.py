from __future__ import annotations

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto
from core.domain.dtos.consumption_series_dto import ConsumptionSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.models.bucket_model import choose_granularity, list_buckets
from interfaces.adapters.repositories.i_production_repository import IProductionRepository


class GetConsumptionSeriesUseCase:
    def __init__(self, production_repository: IProductionRepository) -> None:
        self._production_repository = production_repository

    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, granularity: Granularity | None
    ) -> ConsumptionSeriesDto:
        chosen = granularity or choose_granularity(period)
        buckets = list_buckets(period, chosen)
        found = self._production_repository.find_points(
            period, chosen, selection.machines, selection.mixers
        )
        by_key = {(point.bucket, point.machine): point for point in found}
        machines = list(dict.fromkeys(point.machine for point in found))
        # Dia sem producao vira zero: o eixo nao pode pular a data.
        return ConsumptionSeriesDto(
            chosen,
            tuple(
                by_key.get((bucket, machine), ConsumptionPointDto(bucket, machine, 0, 0, 0))
                for bucket in buckets
                for machine in machines
            ),
        )
