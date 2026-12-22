from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from core.domain.dtos.machine_dto import MachineDto


@dataclass(frozen=True)
class OptionsDto:
    """O que a tela pode filtrar, lido dos dados: nada de ano ou mes fixo no codigo."""

    first_date: date | None
    last_date: date | None
    machines: tuple[MachineDto, ...]
    mixers: tuple[str, ...]
