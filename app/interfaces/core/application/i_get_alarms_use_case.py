from __future__ import annotations

from typing import Protocol

from core.domain.dtos.alarms_dto import AlarmsDto
from core.domain.dtos.period_dto import PeriodDto


class IGetAlarmsUseCase(Protocol):
    def execute(self, period: PeriodDto, areas: tuple[str, ...]) -> AlarmsDto:
        """Falhas e avisos do periodo. `areas` vazia traz todas."""
        ...
