from __future__ import annotations

from typing import Protocol

from core.domain.dtos.sync_status_dto import SyncStatusDto


class IGetSyncStatusUseCase(Protocol):
    def execute(self) -> SyncStatusDto:
        """Se os dados do supervisorio estao chegando."""
        ...
