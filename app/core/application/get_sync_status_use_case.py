from __future__ import annotations

from core.domain.constants.sync_constants import MAX_MINUTES_WITHOUT_SUCCESS
from core.domain.dtos.sync_status_dto import SyncState, SyncStatusDto
from core.domain.dtos.sync_table_dto import SyncTableDto
from interfaces.adapters.repositories.i_sync_status_repository import ISyncStatusRepository


class GetSyncStatusUseCase:
    def __init__(self, sync_status_repository: ISyncStatusRepository) -> None:
        self._sync_status_repository = sync_status_repository

    def execute(self) -> SyncStatusDto:
        tables = tuple(self._sync_status_repository.find_tables())
        successes = [table.last_success_at for table in tables if table.last_success_at]
        return SyncStatusDto(self._state(tables), min(successes, default=None), tables)

    @staticmethod
    def _state(tables: tuple[SyncTableDto, ...]) -> SyncState:
        if not tables:
            return "unknown"
        minutes = [table.minutes_since_success for table in tables]
        delayed = any(value is None or value > MAX_MINUTES_WITHOUT_SUCCESS for value in minutes)
        return "delayed" if delayed else "ok"
