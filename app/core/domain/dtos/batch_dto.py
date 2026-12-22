from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class BatchDto:
    """Batelada como foi gravada, sem descartar leitura estranha."""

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
