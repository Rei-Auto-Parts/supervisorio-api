from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ComponentDosingDto:
    """Dosagem de um componente no periodo.

    `total_kg` soma toda leitura valida. Os demais numeros so usam bateladas com receita
    gravada (`compared_batches`); `deviation_pct` compara as somas, e nao a media dos
    percentuais, para uma batelada pequena nao pesar mais que uma grande.
    """

    component: str
    name: str
    unit: str
    total: float
    batches: int
    ignored_readings: int
    compared_batches: int
    average_target: float | None
    average_actual: float | None
    deviation_pct: float | None
    low_deviation_pct: float | None
    high_deviation_pct: float | None
    excess: float | None
