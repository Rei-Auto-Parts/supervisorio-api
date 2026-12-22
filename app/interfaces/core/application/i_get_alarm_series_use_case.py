from __future__ import annotations

from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.alarms_dto import AlarmSeriesDto
from core.domain.dtos.period_dto import PeriodDto


class IGetAlarmSeriesUseCase(Protocol):
    def execute(
        self,
        period: PeriodDto,
        areas: tuple[str, ...],
        granularity: Granularity | None,
        tag: str | None,
    ) -> AlarmSeriesDto:
        """Falhas e avisos ao longo do tempo, ou de um alarme so."""
        ...
