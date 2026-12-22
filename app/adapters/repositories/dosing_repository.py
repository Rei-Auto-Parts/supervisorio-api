from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import Engine, text

from adapters.repositories.machine_filter import BATCH_FILTER, selection_params
from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.component_dosing_dto import ComponentDosingDto
from core.domain.dtos.dosing_point_dto import DosingPointDto
from core.domain.dtos.period_dto import PeriodDto

# So compara batelada com as duas pontas: peso valido e receita gravada.
COMPARED = "actual IS NOT NULL AND target IS NOT NULL"
DEVIATION = (
    f"((sum(actual) FILTER (WHERE {COMPARED}) / nullif(sum(target) FILTER (WHERE {COMPARED}), 0) "
    "- 1) * 100)::float"
)

COMPONENTS = text(f"""
    WITH dosed AS (
        SELECT component,
               coalesce(sum(actual), 0)::float AS total,
               count(*) AS batches,
               count(*) FILTER (WHERE ignored) AS ignored_readings,
               count(*) FILTER (WHERE {COMPARED}) AS compared_batches,
               (avg(target) FILTER (WHERE {COMPARED}))::float AS average_target,
               (avg(actual) FILTER (WHERE {COMPARED}))::float AS average_actual,
               {DEVIATION} AS deviation_pct,
               percentile_cont(ARRAY[0.1, 0.9]) WITHIN GROUP (
                   ORDER BY ((actual / target - 1) * 100)::float
               ) FILTER (WHERE {COMPARED}) AS spread,
               (sum(actual - target) FILTER (WHERE {COMPARED}))::float AS excess
        FROM app.batch_component WHERE {BATCH_FILTER} GROUP BY component
    )
    SELECT c.code AS component, c.name, c.unit,
           coalesce(d.total, 0) AS total,
           coalesce(d.batches, 0) AS batches,
           coalesce(d.ignored_readings, 0) AS ignored_readings,
           coalesce(d.compared_batches, 0) AS compared_batches,
           d.average_target, d.average_actual, d.deviation_pct,
           d.spread[1] AS low_deviation_pct, d.spread[2] AS high_deviation_pct, d.excess
    FROM app.component c LEFT JOIN dosed d ON d.component = c.code
    ORDER BY c.sort_order
    """)

POINTS = text(f"""
    SELECT date_trunc(:granularity, batch_date)::date AS bucket, mixer,
           count(*) FILTER (WHERE {COMPARED}) AS compared_batches,
           {DEVIATION} AS deviation_pct
    FROM app.batch_component WHERE component = :component AND {BATCH_FILTER}
    GROUP BY 1, 2 ORDER BY 1, 2
    """)

COMPONENT_EXISTS = text("SELECT EXISTS (SELECT 1 FROM app.component WHERE code = :component)")


class DosingRepository:
    """Peso real contra receita, pela view `app.batch_component`."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def component_exists(self, component: str) -> bool:
        with self._engine.connect() as connection:
            return bool(connection.execute(COMPONENT_EXISTS, {"component": component}).scalar_one())

    def find_components(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> list[ComponentDosingDto]:
        params = {
            "start": period.start,
            "end": period.end,
            **selection_params(machines, mixers),
        }
        with self._engine.connect() as connection:
            rows = connection.execute(COMPONENTS, params).mappings().all()
        return [ComponentDosingDto(**row) for row in rows]

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        component: str,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[DosingPointDto]:
        params = {
            "start": period.start,
            "end": period.end,
            "granularity": granularity,
            "component": component,
            **selection_params(machines, mixers),
        }
        with self._engine.connect() as connection:
            rows = connection.execute(POINTS, params).mappings().all()
        return [DosingPointDto(**row) for row in rows]
