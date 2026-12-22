from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RecipeDto:
    """Uso de uma receita num misturador, com o ajuste mais recente do periodo."""

    recipe: str
    mixer: str
    batches: int
    last_used_at: datetime
    typical_cycle_s: float | None
    sand: float | None
    bentonite: float | None
    imported_bentonite: float | None
    coal: float | None
    dextrin: float | None
    water: float | None
    dry_mix_s: float | None
    wet_mix_s: float | None
    discharge_s: float | None


@dataclass(frozen=True)
class RecipeChangeDto:
    changed_at: datetime
    recipe: str
    mixer: str
    parameter: str
    before: float
    after: float


@dataclass(frozen=True)
class RecipesDto:
    recipes: tuple[RecipeDto, ...]
    changes: tuple[RecipeChangeDto, ...]
