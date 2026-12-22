from __future__ import annotations

from typing import Protocol

from core.domain.dtos.batches_page_dto import BatchesPageDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto


class IListBatchesUseCase(Protocol):
    def execute(
        self, period: PeriodDto, selection: ProductionFilterDto, page: int, page_size: int
    ) -> BatchesPageDto:
        """Uma pagina de bateladas, da mais recente para a mais antiga."""
        ...
