from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.alarms_dto import (
    AlarmAreaDto,
    AlarmCellDto,
    AlarmPointDto,
    AlarmRankDto,
    AlarmTotalsDto,
    OpenAlarmDto,
)
from core.domain.dtos.period_dto import PeriodDto


class IAlarmRepository(Protocol):
    """Alarmes ja casados pela view `app.alarm`. `areas` vazia traz todas. Nunca escreve."""

    def find_totals(self, period: PeriodDto, areas: Sequence[str]) -> AlarmTotalsDto: ...

    def find_areas(self, period: PeriodDto) -> list[AlarmAreaDto]: ...

    def find_ranking(self, period: PeriodDto, areas: Sequence[str]) -> list[AlarmRankDto]: ...

    def find_cells(self, period: PeriodDto, areas: Sequence[str]) -> list[AlarmCellDto]: ...

    def find_open(self, period: PeriodDto, areas: Sequence[str]) -> list[OpenAlarmDto]: ...

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        areas: Sequence[str],
        tag: str | None,
    ) -> list[AlarmPointDto]: ...
