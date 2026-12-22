from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from adapters.controllers.query_params import Period
from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.alarms_dto import AlarmsDto, AlarmSeriesDto
from core.domain.errors.too_many_buckets_error import TooManyBucketsError
from interfaces.core.application.i_get_alarm_series_use_case import IGetAlarmSeriesUseCase
from interfaces.core.application.i_get_alarms_use_case import IGetAlarmsUseCase

Areas = Annotated[list[str] | None, Query(description="Area (repetivel); sem ela, todas")]


class AlarmsController:
    """Falhas e avisos do supervisorio, sem os que piscam no mesmo segundo."""

    def __init__(
        self,
        get_alarms_use_case: IGetAlarmsUseCase,
        get_alarm_series_use_case: IGetAlarmSeriesUseCase,
    ) -> None:
        self._get_alarms_use_case = get_alarms_use_case
        self._get_alarm_series_use_case = get_alarm_series_use_case
        self.router = APIRouter(prefix="/alarms", tags=["alarmes"])
        self.router.add_api_route(
            "",
            self.get_alarms,
            methods=["GET"],
            response_model=AlarmsDto,
            summary="Totais, areas, ranking, horarios e alarmes sem normalizacao",
        )
        self.router.add_api_route(
            "/series",
            self.get_series,
            methods=["GET"],
            response_model=AlarmSeriesDto,
            summary="Falhas e avisos ao longo do tempo, ou de um alarme so",
        )

    def get_alarms(self, period: Period, area: Areas = None) -> AlarmsDto:
        return self._get_alarms_use_case.execute(period, tuple(area or ()))

    def get_series(
        self,
        period: Period,
        area: Areas = None,
        tag: Annotated[str | None, Query(description="Codigo do alarme")] = None,
        granularity: Annotated[
            Granularity | None, Query(description="Sem ela, depende do tamanho do periodo")
        ] = None,
    ) -> AlarmSeriesDto:
        try:
            return self._get_alarm_series_use_case.execute(
                period, tuple(area or ()), granularity, tag
            )
        except TooManyBucketsError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
