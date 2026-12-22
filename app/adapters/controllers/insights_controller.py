from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from adapters.controllers.query_params import Period, Selection
from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_series_dto import ComponentSeriesDto
from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.production_pace_dto import ProductionPaceDto
from core.domain.dtos.recipes_dto import RecipesDto
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from interfaces.core.application.i_get_component_series_use_case import IGetComponentSeriesUseCase
from interfaces.core.application.i_get_flow_use_case import IGetFlowUseCase
from interfaces.core.application.i_get_production_pace_use_case import IGetProductionPaceUseCase
from interfaces.core.application.i_get_recipes_use_case import IGetRecipesUseCase


class InsightsController:
    """Fluxo da areia, consumo por componente, ritmo da moldagem e receitas."""

    def __init__(
        self,
        get_flow_use_case: IGetFlowUseCase,
        get_component_series_use_case: IGetComponentSeriesUseCase,
        get_production_pace_use_case: IGetProductionPaceUseCase,
        get_recipes_use_case: IGetRecipesUseCase,
    ) -> None:
        self._get_flow_use_case = get_flow_use_case
        self._get_component_series_use_case = get_component_series_use_case
        self._get_production_pace_use_case = get_production_pace_use_case
        self._get_recipes_use_case = get_recipes_use_case
        self.router = APIRouter()
        self.router.add_api_route(
            "/flow",
            self.get_flow,
            methods=["GET"],
            response_model=list[FlowLinkDto],
            tags=["consumo"],
            summary="Areia de cada misturador para cada moldadora",
        )
        self.router.add_api_route(
            "/consumption/components",
            self.get_component_series,
            methods=["GET"],
            response_model=ComponentSeriesDto,
            tags=["consumo"],
            summary="Consumo de cada componente ao longo do tempo",
        )
        self.router.add_api_route(
            "/production/pace",
            self.get_pace,
            methods=["GET"],
            response_model=ProductionPaceDto,
            tags=["producao"],
            summary="Ritmo por hora e intervalos sem molde",
        )
        self.router.add_api_route(
            "/recipes",
            self.get_recipes,
            methods=["GET"],
            response_model=RecipesDto,
            tags=["receitas"],
            summary="Receitas usadas e ajustes feitos nelas",
        )

    def get_flow(self, period: Period, selection: Selection) -> tuple[FlowLinkDto, ...]:
        return self._get_flow_use_case.execute(period, selection)

    def get_component_series(
        self,
        period: Period,
        selection: Selection,
        granularity: Annotated[
            Granularity | None, Query(description="Sem ela, depende do tamanho do periodo")
        ] = None,
    ) -> ComponentSeriesDto:
        try:
            return self._get_component_series_use_case.execute(period, selection, granularity)
        except TooManyBucketsError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    def get_pace(self, period: Period, selection: Selection) -> ProductionPaceDto:
        return self._get_production_pace_use_case.execute(period, selection)

    def get_recipes(self, period: Period, selection: Selection) -> RecipesDto:
        return self._get_recipes_use_case.execute(period, selection)
