from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_series_dto import ComponentPointDto
from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_pace_dto import ProductionPaceDto
from core.domain.dtos.recipes_dto import RecipesDto


class IInsightRepository(Protocol):
    """Leituras que cruzam bateladas, moldes e receitas. Nunca escreve."""

    def find_flow(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> list[FlowLinkDto]: ...

    def find_component_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[ComponentPointDto]:
        """Total de cada componente por ponto do eixo e moldadora."""
        ...

    def find_pace(self, period: PeriodDto, machines: Sequence[str]) -> ProductionPaceDto: ...

    def find_recipes(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> RecipesDto: ...
