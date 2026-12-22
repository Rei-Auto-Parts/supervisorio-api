from __future__ import annotations

from core.domain.dtos.batches_page_dto import BatchesPageDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from interfaces.adapters.repositories.i_batch_repository import IBatchRepository


class ListBatchesUseCase:
    def __init__(self, batch_repository: IBatchRepository) -> None:
        self._batch_repository = batch_repository

    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, page: int, page_size: int
    ) -> BatchesPageDto:
        machines, mixers = selection.machines, selection.mixers
        items = self._batch_repository.find_batches(
            period, machines, mixers, limit=page_size, offset=(page - 1) * page_size
        )
        total = self._batch_repository.count_batches(period, machines, mixers)
        return BatchesPageDto(tuple(items), total, page, page_size)
