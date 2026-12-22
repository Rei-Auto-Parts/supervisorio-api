from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class ConsumptionPointDto:
    bucket: date
    machine: str
    molds: float
    batches: int
    sand_kg: float
