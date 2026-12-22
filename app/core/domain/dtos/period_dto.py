from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class PeriodDto:
    """Dias inclusivos, em horario local da fabrica."""

    start: date
    end: date
