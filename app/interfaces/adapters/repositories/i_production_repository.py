from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto
from core.domain.dtos.options_dto import OptionsDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.period_totals_dto import PeriodTotalsDto


class IProductionRepository(Protocol):
    """Moldes e bateladas ja tratados pelas views do schema `app`. Nunca escreve."""

    def find_options(self) -> OptionsDto:
        """Primeira e ultima data com dados, moldadoras e misturadores."""
        ...

    def find_totals(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> PeriodTotalsDto:
        """Totais por moldadora. `mixers` recorta so a areia e as bateladas."""
        ...

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[ConsumptionPointDto]:
        """Um item por ponto do eixo e moldadora que teve producao."""
        ...
