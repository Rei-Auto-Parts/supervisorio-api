from __future__ import annotations

from dataclasses import asdict
from datetime import date

from fastapi import APIRouter
from pydantic import BaseModel

from interfaces.core.application.i_get_options_use_case import IGetOptionsUseCase


class MachineResponse(BaseModel):
    name: str
    active: bool


class OptionsResponse(BaseModel):
    first_date: date | None
    last_date: date | None
    machines: list[MachineResponse]
    mixers: list[str]


class OptionsController:
    """GET /options: datas, moldadoras e misturadores que existem nos dados."""

    def __init__(self, get_options_use_case: IGetOptionsUseCase) -> None:
        self._get_options_use_case = get_options_use_case
        self.router = APIRouter(tags=["filtros"])
        self.router.add_api_route(
            "/options",
            self.get_options,
            methods=["GET"],
            response_model=OptionsResponse,
            summary="Opcoes dos filtros, lidas dos dados",
        )

    def get_options(self) -> OptionsResponse:
        return OptionsResponse.model_validate(asdict(self._get_options_use_case.execute()))
