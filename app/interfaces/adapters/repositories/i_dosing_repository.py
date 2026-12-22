from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_dosing_dto import ComponentDosingDto
from core.domain.dtos.dosing_point_dto import DosingPointDto
from core.domain.dtos.period_dto import PeriodDto


class IDosingRepository(Protocol):
    """Peso real contra receita, por componente. Nunca escreve."""

    def component_exists(self, component: str) -> bool: ...

    def find_components(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> list[ComponentDosingDto]:
        """Um item por componente cadastrado, mesmo sem batelada no periodo."""
        ...

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        component: str,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[DosingPointDto]:
        """Desvio do componente por ponto do eixo e misturador."""
        ...
