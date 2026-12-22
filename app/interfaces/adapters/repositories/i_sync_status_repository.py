from __future__ import annotations

from typing import Protocol

from core.domain.dtos.sync_table_dto import SyncTableDto


class ISyncStatusRepository(Protocol):
    def find_tables(self) -> list[SyncTableDto]:
        """Situacao por tabela; vazio se o sincronizador ainda nao grava o status."""
        ...
