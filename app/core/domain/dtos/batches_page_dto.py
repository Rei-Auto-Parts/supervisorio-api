from __future__ import annotations

from dataclasses import dataclass

from core.domain.dtos.batch_dto import BatchDto


@dataclass(frozen=True)
class BatchesPageDto:
    items: tuple[BatchDto, ...]
    total: int
    page: int
    page_size: int
