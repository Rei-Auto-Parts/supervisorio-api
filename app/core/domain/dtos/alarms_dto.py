from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.period_dto import PeriodDto

AlarmKind = Literal["fault", "warning"]


@dataclass(frozen=True)
class AlarmTotalsDto:
    """`flickers` sao os que ligam e desligam no mesmo segundo; ficam fora dos demais numeros."""

    period: PeriodDto
    faults: int
    warnings: int
    flickers: int
    fault_minutes: float


@dataclass(frozen=True)
class AlarmAreaDto:
    area: str
    faults: int
    warnings: int
    fault_minutes: float


@dataclass(frozen=True)
class AlarmRankDto:
    tag: str
    message: str
    kind: AlarmKind
    area: str
    occurrences: int
    minutes: float
    typical_s: float | None
    last_at: datetime


@dataclass(frozen=True)
class AlarmCellDto:
    """Falhas somadas naquele dia da semana (1 = segunda) e hora."""

    weekday: int
    hour: int
    faults: int


@dataclass(frozen=True)
class OpenAlarmDto:
    """Alarme cuja ultima ocorrencia no periodo nao tem normalizacao gravada."""

    tag: str
    message: str
    kind: AlarmKind
    area: str
    started_at: datetime


@dataclass(frozen=True)
class AlarmsDto:
    current: AlarmTotalsDto
    previous: AlarmTotalsDto
    areas: tuple[AlarmAreaDto, ...]
    ranking: tuple[AlarmRankDto, ...]
    cells: tuple[AlarmCellDto, ...]
    open: tuple[OpenAlarmDto, ...]


@dataclass(frozen=True)
class AlarmPointDto:
    bucket: date
    faults: int
    warnings: int
    fault_minutes: float


@dataclass(frozen=True)
class AlarmSeriesDto:
    granularity: Granularity
    points: tuple[AlarmPointDto, ...]
