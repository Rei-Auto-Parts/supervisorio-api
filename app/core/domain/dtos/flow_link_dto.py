from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FlowLinkDto:
    """Areia que saiu de um misturador para uma moldadora."""

    mixer: str
    machine: str
    batches: int
    sand_kg: float
