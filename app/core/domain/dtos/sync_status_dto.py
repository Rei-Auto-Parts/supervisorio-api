from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from core.domain.dtos.sync_table_dto import SyncTableDto

SyncState = Literal["ok", "delayed", "unknown"]


@dataclass(frozen=True)
class SyncStatusDto:
    state: SyncState
    last_success_at: datetime | None
    tables: tuple[SyncTableDto, ...]
