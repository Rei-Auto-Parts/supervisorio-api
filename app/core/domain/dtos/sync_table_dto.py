from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SyncTableDto:
    """Situacao de uma tabela copiada. O texto do erro nao sai daqui: pode citar o servidor."""

    table: str
    last_success_at: datetime | None
    minutes_since_success: int | None
    has_error: bool
