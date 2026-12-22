from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class DosingPointDto:
    bucket: date
    mixer: str
    compared_batches: int
    deviation_pct: float | None
