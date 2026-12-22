from __future__ import annotations

from collections.abc import Sequence
from typing import Any

# Sem escolha na tela, valem as moldadoras ativas; pedir uma inativa pelo nome mostra o historico.
MACHINE_FILTER = (
    "machine = ANY(CASE WHEN cardinality(CAST(:machines AS text[])) > 0 "
    "THEN CAST(:machines AS text[]) "
    "ELSE ARRAY(SELECT name FROM app.machine WHERE active) END)"
)
MIXER_FILTER = "(cardinality(CAST(:mixers AS text[])) = 0 OR mixer = ANY(CAST(:mixers AS text[])))"
BATCH_FILTER = f"batch_date BETWEEN :start AND :end AND {MACHINE_FILTER} AND {MIXER_FILTER}"
# O fim e inclusivo: o registro das 23:59 do ultimo dia entra.
MOLD_FILTER = (
    "recorded_at >= CAST(:start AS date) AND recorded_at < CAST(:end AS date) + 1 "
    f"AND {MACHINE_FILTER}"
)


def selection_params(machines: Sequence[str], mixers: Sequence[str]) -> dict[str, Any]:
    return {"machines": list(machines), "mixers": list(mixers)}
