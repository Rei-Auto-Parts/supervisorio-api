from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import fields
from decimal import Decimal
from typing import Any

from sqlalchemy import Engine, text

from adapters.repositories.machine_filter import BATCH_FILTER, selection_params
from core.domain.dtos.batch_dto import BatchDto
from core.domain.dtos.period_dto import PeriodDto

COLUMNS = ", ".join(field.name for field in fields(BatchDto))
# `batch_date` na frente deixa o banco usar o indice por data.
FIND = text(
    f"SELECT {COLUMNS} FROM app.batch WHERE {BATCH_FILTER} "
    "ORDER BY batch_date DESC, started_at DESC NULLS LAST, mixer, source_id DESC "
    "LIMIT :limit OFFSET :offset"
)
COUNT = text(f"SELECT count(*) FROM app.batch WHERE {BATCH_FILTER}")


class BatchRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find_batches(
        self,
        period: PeriodDto,
        machines: Sequence[str],
        mixers: Sequence[str],
        limit: int,
        offset: int,
    ) -> list[BatchDto]:
        params = {**self._params(period, machines, mixers), "limit": limit, "offset": offset}
        with self._engine.connect() as connection:
            rows = connection.execute(FIND, params).mappings().all()
        return [self._to_batch(row) for row in rows]

    def count_batches(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> int:
        with self._engine.connect() as connection:
            return int(
                connection.execute(COUNT, self._params(period, machines, mixers)).scalar_one()
            )

    @staticmethod
    def _params(
        period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> dict[str, Any]:
        return {"start": period.start, "end": period.end, **selection_params(machines, mixers)}

    @staticmethod
    def _to_batch(row: Mapping[Any, Any]) -> BatchDto:
        values: dict[str, Any] = {
            key: float(value) if isinstance(value, Decimal) else value for key, value in row.items()
        }
        return BatchDto(**values)
