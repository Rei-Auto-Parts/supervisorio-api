from __future__ import annotations

from dataclasses import dataclass

from core.domain.dtos.period_totals_dto import PeriodTotalsDto


@dataclass(frozen=True)
class ConsumptionSummaryDto:
    """`comparable` e falso quando o periodo anterior tem dados de menos para comparar."""

    current: PeriodTotalsDto
    previous: PeriodTotalsDto
    comparable: bool
