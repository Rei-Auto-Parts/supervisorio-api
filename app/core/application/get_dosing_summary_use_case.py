from __future__ import annotations

from core.domain.dtos.dosing_summary_dto import DosingSummaryDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.models.period_model import previous_period
from interfaces.adapters.repositories.i_dosing_repository import IDosingRepository


class GetDosingSummaryUseCase:
    def __init__(self, dosing_repository: IDosingRepository) -> None:
        self._dosing_repository = dosing_repository

    def execute(self, period: PeriodDto, selection: ProductionFilterDto) -> DosingSummaryDto:
        before = previous_period(period)
        find = self._dosing_repository.find_components
        return DosingSummaryDto(
            period=period,
            previous_period=before,
            current=tuple(find(period, selection.machines, selection.mixers)),
            previous=tuple(find(before, selection.machines, selection.mixers)),
        )
