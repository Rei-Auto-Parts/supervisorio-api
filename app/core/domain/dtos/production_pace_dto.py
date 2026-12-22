from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MachinePaceDto:
    """Ritmo da moldadora, em segundos entre registros, e o tempo em intervalos sem molde."""

    machine: str
    typical_interval_s: float | None
    slow_interval_s: float | None
    pauses: int
    pause_minutes: float


@dataclass(frozen=True)
class PaceCellDto:
    """Media de moldes por hora naquele dia da semana (1 = segunda) e hora."""

    machine: str
    weekday: int
    hour: int
    molds_per_hour: float


@dataclass(frozen=True)
class PauseClassDto:
    machine: str
    from_minutes: int
    to_minutes: int | None
    pauses: int
    minutes: float


@dataclass(frozen=True)
class PauseDto:
    """Intervalo sem molde. `alarm` e a falha mais longa que comecou nele: coincide, nao prova."""

    machine: str
    started_at: datetime
    ended_at: datetime
    minutes: float
    alarm: str | None


@dataclass(frozen=True)
class ProductionPaceDto:
    machines: tuple[MachinePaceDto, ...]
    cells: tuple[PaceCellDto, ...]
    classes: tuple[PauseClassDto, ...]
    longest: tuple[PauseDto, ...]
