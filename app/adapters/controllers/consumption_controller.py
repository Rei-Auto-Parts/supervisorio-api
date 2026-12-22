from __future__ import annotations

from dataclasses import asdict
from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from adapters.controllers.query_params import Period, Selection
from core.domain.constants.granularity_constants import Granularity
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from interfaces.core.application.i_get_consumption_series_use_case import (
    IGetConsumptionSeriesUseCase,
)
from interfaces.core.application.i_get_consumption_summary_use_case import (
    IGetConsumptionSummaryUseCase,
)


class PeriodResponse(BaseModel):
    start: date
    end: date


class MachineTotalsResponse(BaseModel):
    machine: str
    molds: float
    batches: int
    sand_kg: float


class PeriodTotalsResponse(BaseModel):
    period: PeriodResponse
    active_days: int
    machines: list[MachineTotalsResponse]


class ConsumptionSummaryResponse(BaseModel):
    current: PeriodTotalsResponse
    previous: PeriodTotalsResponse
    comparable: bool


class ConsumptionPointResponse(BaseModel):
    bucket: date
    machine: str
    molds: float
    batches: int
    sand_kg: float


class ConsumptionSeriesResponse(BaseModel):
    granularity: Granularity
    points: list[ConsumptionPointResponse]


class ConsumptionController:
    """Moldes, bateladas e areia por moldadora."""

    def __init__(
        self,
        get_consumption_summary_use_case: IGetConsumptionSummaryUseCase,
        get_consumption_series_use_case: IGetConsumptionSeriesUseCase,
    ) -> None:
        self._get_consumption_summary_use_case = get_consumption_summary_use_case
        self._get_consumption_series_use_case = get_consumption_series_use_case
        self.router = APIRouter(prefix="/consumption", tags=["consumo"])
        self.router.add_api_route(
            "/summary",
            self.get_summary,
            methods=["GET"],
            response_model=ConsumptionSummaryResponse,
            summary="Totais do periodo e do periodo anterior",
        )
        self.router.add_api_route(
            "/series",
            self.get_series,
            methods=["GET"],
            response_model=ConsumptionSeriesResponse,
            summary="Moldes, bateladas e areia por dia, semana, mes ou ano",
        )

    def get_summary(self, period: Period, selection: Selection) -> ConsumptionSummaryResponse:
        summary = self._get_consumption_summary_use_case.execute(period, selection)
        return ConsumptionSummaryResponse.model_validate(asdict(summary))

    def get_series(
        self,
        period: Period,
        selection: Selection,
        granularity: Annotated[
            Granularity | None, Query(description="Sem ela, depende do tamanho do periodo")
        ] = None,
    ) -> ConsumptionSeriesResponse:
        try:
            series = self._get_consumption_series_use_case.execute(period, selection, granularity)
        except TooManyBucketsError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return ConsumptionSeriesResponse.model_validate(asdict(series))
