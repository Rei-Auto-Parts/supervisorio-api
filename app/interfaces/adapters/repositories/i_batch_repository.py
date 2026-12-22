from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from core.domain.dtos.batch_dto import BatchDto
from core.domain.dtos.period_dto import PeriodDto


class IBatchRepository(Protocol):
    """Bateladas dos dois misturadores. Nunca escreve."""

    def find_batches(
        self,
        period: PeriodDto,
        machines: Sequence[str],
        mixers: Sequence[str],
        limit: int,
        offset: int,
    ) -> list[BatchDto]:
        """Da mais recente para a mais antiga."""
        ...

    def count_batches(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> int: ...
