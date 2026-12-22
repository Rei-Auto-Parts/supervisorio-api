from __future__ import annotations

from dataclasses import asdict
from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from adapters.controllers.consumption_controller import PeriodResponse
from adapters.controllers.query_params import Period, Selection
from core.domain.constants.granularity_constants import Granularity
from core.domain.errors.component_not_found_error import ComponentNotFoundError
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from interfaces.core.application.i_get_dosing_series_use_case import IGetDosingSeriesUseCase
from interfaces.core.application.i_get_dosing_summary_use_case import IGetDosingSummaryUseCase


class ComponentDosingResponse(BaseModel):
    component: str
    name: str
    unit: str
    total: float
    batches: int
    ignored_readings: int
    compared_batches: int
    average_target: float | None
    average_actual: float | None
    deviation_pct: float | None
    low_deviation_pct: float | None
    high_deviation_pct: float | None
    excess: float | None


class DosingSummaryResponse(BaseModel):
    period: PeriodResponse
    previous_period: PeriodResponse
    current: list[ComponentDosingResponse]
    previous: list[ComponentDosingResponse]


class DosingPointResponse(BaseModel):
    bucket: date
    mixer: str
    compared_batches: int
    deviation_pct: float | None


class DosingSeriesResponse(BaseModel):
    granularity: Granularity
    points: list[DosingPointResponse]


class DosingController:
    """Peso real contra o pedido na receita."""

    def __init__(
        self,
        get_dosing_summary_use_case: IGetDosingSummaryUseCase,
        get_dosing_series_use_case: IGetDosingSeriesUseCase,
    ) -> None:
        self._get_dosing_summary_use_case = get_dosing_summary_use_case
        self._get_dosing_series_use_case = get_dosing_series_use_case
        self.router = APIRouter(prefix="/dosing", tags=["dosagem"])
        self.router.add_api_route(
            "/summary",
            self.get_summary,
            methods=["GET"],
            response_model=DosingSummaryResponse,
            summary="Dosagem por componente no periodo e no periodo anterior",
        )
        self.router.add_api_route(
            "/series",
            self.get_series,
            methods=["GET"],
            response_model=DosingSeriesResponse,
            summary="Desvio de um componente ao longo do tempo, por misturador",
        )

    def get_summary(self, period: Period, selection: Selection) -> DosingSummaryResponse:
        summary = self._get_dosing_summary_use_case.execute(period, selection)
        return DosingSummaryResponse.model_validate(asdict(summary))

    def get_series(
        self,
        period: Period,
        selection: Selection,
        component: Annotated[str, Query(description="Codigo do componente")] = "sand",
        granularity: Annotated[
            Granularity | None, Query(description="Sem ela, depende do tamanho do periodo")
        ] = None,
    ) -> DosingSeriesResponse:
        try:
            series = self._get_dosing_series_use_case.execute(
                period, selection, component, granularity
            )
        except ComponentNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        except TooManyBucketsError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return DosingSeriesResponse.model_validate(asdict(series))
