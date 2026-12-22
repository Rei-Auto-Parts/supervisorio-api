from __future__ import annotations

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.dosing_point_dto import DosingPointDto
from core.domain.dtos.dosing_series_dto import DosingSeriesDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.errors.component_not_found_error import ComponentNotFoundError
from core.domain.models.bucket_model import choose_granularity, list_buckets
from interfaces.adapters.repositories.i_dosing_repository import IDosingRepository


class GetDosingSeriesUseCase:
    def __init__(self, dosing_repository: IDosingRepository) -> None:
        self._dosing_repository = dosing_repository

    def execute(
        self,
        period: PeriodDto,
        selection: ProductionFilterDto,
        component: str,
        granularity: Granularity | None,
    ) -> DosingSeriesDto:
        if not self._dosing_repository.component_exists(component):
            raise ComponentNotFoundError(component)
        chosen = granularity or choose_granularity(period)
        buckets = list_buckets(period, chosen)
        found = self._dosing_repository.find_points(
            period, chosen, component, selection.machines, selection.mixers
        )
        by_key = {(point.bucket, point.mixer): point for point in found}
        mixers = sorted({point.mixer for point in found})
        # Sem batelada nao ha desvio: o ponto existe, com valor nulo, e nao zero.
        return DosingSeriesDto(
            chosen,
            tuple(
                by_key.get((bucket, mixer), DosingPointDto(bucket, mixer, 0, None))
                for bucket in buckets
                for mixer in mixers
            ),
        )
