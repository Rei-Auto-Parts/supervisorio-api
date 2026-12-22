from __future__ import annotations

from core.domain.dtos.options_dto import OptionsDto
from interfaces.adapters.repositories.i_production_repository import IProductionRepository


class GetOptionsUseCase:
    def __init__(self, production_repository: IProductionRepository) -> None:
        self._production_repository = production_repository

    def execute(self) -> OptionsDto:
        return self._production_repository.find_options()
