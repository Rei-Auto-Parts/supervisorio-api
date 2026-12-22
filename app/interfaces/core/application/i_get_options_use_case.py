from __future__ import annotations

from typing import Protocol

from core.domain.dtos.options_dto import OptionsDto


class IGetOptionsUseCase(Protocol):
    def execute(self) -> OptionsDto:
        """O que a tela pode filtrar."""
        ...
