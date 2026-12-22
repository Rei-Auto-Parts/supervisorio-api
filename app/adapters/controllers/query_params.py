from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import Depends, HTTPException, Query

from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_filter_dto import ProductionFilterDto
from core.domain.errors.invalid_period_error import InvalidPeriodError
from core.domain.models.period_model import build_period


def read_period(
    start: Annotated[date, Query(description="Primeiro dia, inclusivo (AAAA-MM-DD)")],
    end: Annotated[date, Query(description="Ultimo dia, inclusivo (AAAA-MM-DD)")],
) -> PeriodDto:
    try:
        return build_period(start, end)
    except InvalidPeriodError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


def read_selection(
    machine: Annotated[
        list[str] | None, Query(description="Moldadora (repetivel); sem ela, as ativas")
    ] = None,
    mixer: Annotated[
        list[str] | None, Query(description="Misturador (repetivel); sem ele, todos")
    ] = None,
) -> ProductionFilterDto:
    return ProductionFilterDto(tuple(machine or ()), tuple(mixer or ()))


Period = Annotated[PeriodDto, Depends(read_period)]
Selection = Annotated[ProductionFilterDto, Depends(read_selection)]
