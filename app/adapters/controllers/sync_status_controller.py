from __future__ import annotations

from dataclasses import asdict
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from core.domain.dtos.sync_status_dto import SyncState
from interfaces.core.application.i_get_sync_status_use_case import IGetSyncStatusUseCase


class SyncTableResponse(BaseModel):
    table: str
    last_success_at: datetime | None
    minutes_since_success: int | None
    has_error: bool


class SyncStatusResponse(BaseModel):
    state: SyncState
    last_success_at: datetime | None
    tables: list[SyncTableResponse]


class SyncStatusController:
    """GET /sync-status: se os dados do supervisorio estao chegando."""

    def __init__(self, get_sync_status_use_case: IGetSyncStatusUseCase) -> None:
        self._get_sync_status_use_case = get_sync_status_use_case
        self.router = APIRouter(tags=["saude"])
        self.router.add_api_route(
            "/sync-status",
            self.get_sync_status,
            methods=["GET"],
            response_model=SyncStatusResponse,
            summary="Ultima sincronizacao com o supervisorio",
        )

    def get_sync_status(self) -> SyncStatusResponse:
        return SyncStatusResponse.model_validate(asdict(self._get_sync_status_use_case.execute()))
