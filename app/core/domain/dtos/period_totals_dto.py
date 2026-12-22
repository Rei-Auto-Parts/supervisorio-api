from __future__ import annotations

from dataclasses import dataclass

from core.domain.dtos.machine_totals_dto import MachineTotalsDto
from core.domain.dtos.period_dto import PeriodDto


@dataclass(frozen=True)
class PeriodTotalsDto:
    period: PeriodDto
    active_days: int
    machines: tuple[MachineTotalsDto, ...]
