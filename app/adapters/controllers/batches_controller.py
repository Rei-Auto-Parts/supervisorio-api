from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel

from adapters.controllers.query_params import Period, Selection
from core.domain.constants.batch_constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from interfaces.core.application.i_list_batches_use_case import IListBatchesUseCase


class BatchResponse(BaseModel):
    source_id: int | None
    mixer: str
    machine: str | None
    recipe: str | None
    started_at: datetime | None
    finished_at: datetime | None
    sand_actual: float | None
    sand_target: float | None
    bentonite_actual: float | None
    bentonite_target: float | None
    imported_bentonite_actual: float | None
    imported_bentonite_target: float | None
    coal_actual: float | None
    coal_target: float | None
    dextrin_actual: float | None
    dextrin_target: float | None
    water_actual: float | None
    water_target: float | None


class BatchesPageResponse(BaseModel):
    items: list[BatchResponse]
    total: int
    page: int
    page_size: int


class BatchesController:
    """GET /batches: as bateladas do periodo, uma a uma."""

    def __init__(self, list_batches_use_case: IListBatchesUseCase) -> None:
        self._list_batches_use_case = list_batches_use_case
        self.router = APIRouter(tags=["bateladas"])
        self.router.add_api_route(
            "/batches",
            self.list_batches,
            methods=["GET"],
            response_model=BatchesPageResponse,
            summary="Bateladas do periodo, da mais recente para a mais antiga",
        )

    def list_batches(
        self,
        period: Period,
        selection: Selection,
        page: Annotated[int, Query(ge=1)] = 1,
        page_size: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
    ) -> BatchesPageResponse:
        result = self._list_batches_use_case.execute(period, selection, page, page_size)
        return BatchesPageResponse.model_validate(asdict(result))
