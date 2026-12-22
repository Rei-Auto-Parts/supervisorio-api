from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MachineTotalsDto:
    machine: str
    molds: float
    batches: int
    sand_kg: float
