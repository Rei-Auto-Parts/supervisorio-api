from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import Engine, TextClause, text

from adapters.repositories.machine_filter import BATCH_FILTER, MOLD_FILTER, selection_params
from adapters.repositories.production_repository import VALID_SAND
from core.domain.constants.granularity_constants import Granularity
from core.domain.constants.pause_constants import (
    LONGEST_PAUSES,
    MAX_PAUSE_MINUTES,
    MIN_PAUSE_MINUTES,
)
from core.domain.constants.recipe_constants import MAX_RECIPE_CHANGES
from core.domain.dtos.component_series_dto import ComponentPointDto
from core.domain.dtos.flow_link_dto import FlowLinkDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.production_pace_dto import (
    MachinePaceDto,
    PaceCellDto,
    PauseClassDto,
    PauseDto,
    ProductionPaceDto,
)
from core.domain.dtos.recipes_dto import RecipeChangeDto, RecipeDto, RecipesDto

FLOW = text(f"""
    SELECT mixer, machine, count(*) AS batches, coalesce(sum({VALID_SAND}), 0)::float AS sand_kg
    FROM app.batch WHERE {BATCH_FILTER} GROUP BY 1, 2 ORDER BY 1, 2
    """)

COMPONENT_POINTS = text(f"""
    SELECT date_trunc(:granularity, batch_date)::date AS bucket, b.machine, b.component,
           coalesce(sum(b.actual), 0)::float AS total
    FROM (SELECT * FROM app.batch_component WHERE {BATCH_FILTER}) b
    JOIN app.component c ON c.code = b.component
    JOIN app.machine m ON m.name = b.machine
    GROUP BY 1, 2, 3, c.sort_order, m.sort_order
    ORDER BY m.sort_order, c.sort_order, 1
    """)

# Intervalo entre um registro e o anterior da mesma moldadora, dentro do periodo.
GAPS = f"""
    WITH gaps AS (
        SELECT machine, recorded_at AS ended_at,
               lag(recorded_at) OVER (PARTITION BY machine ORDER BY recorded_at) AS started_at
        FROM app.mold_record WHERE {MOLD_FILTER}
    ), timed AS (
        SELECT *, extract(epoch FROM ended_at - started_at)::float8 AS seconds
        FROM gaps WHERE started_at IS NOT NULL
    )
"""
IS_PAUSE = f"seconds >= {MIN_PAUSE_MINUTES * 60} AND seconds <= {MAX_PAUSE_MINUTES * 60}"

MACHINE_PACE = text(f"""{GAPS}
    SELECT t.machine,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY seconds) AS typical_interval_s,
           percentile_cont(0.9) WITHIN GROUP (ORDER BY seconds) AS slow_interval_s,
           count(*) FILTER (WHERE {IS_PAUSE}) AS pauses,
           coalesce(sum(seconds) FILTER (WHERE {IS_PAUSE}), 0) / 60 AS pause_minutes
    FROM timed t JOIN app.machine m ON m.name = t.machine
    GROUP BY t.machine, m.sort_order ORDER BY m.sort_order
    """)

PAUSE_CLASSES = text(f"""{GAPS}
    SELECT m.name AS machine, c.from_minutes, c.to_minutes,
           count(t.seconds) AS pauses, coalesce(sum(t.seconds), 0) / 60 AS minutes
    FROM app.machine m
    CROSS JOIN (VALUES ({MIN_PAUSE_MINUTES}, 15), (15, 60), (60, {MAX_PAUSE_MINUTES}),
                       ({MAX_PAUSE_MINUTES}, NULL)) AS c (from_minutes, to_minutes)
    LEFT JOIN timed t ON t.machine = m.name AND t.seconds >= c.from_minutes * 60
        AND (c.to_minutes IS NULL OR t.seconds < c.to_minutes * 60)
    WHERE m.name IN (SELECT DISTINCT machine FROM timed)
    GROUP BY m.name, m.sort_order, c.from_minutes, c.to_minutes
    ORDER BY m.sort_order, c.from_minutes
    """)

LONGEST = text(f"""{GAPS}
    SELECT p.machine, p.started_at, p.ended_at, p.seconds / 60 AS minutes, a.message AS alarm
    FROM (SELECT * FROM timed WHERE {IS_PAUSE} ORDER BY seconds DESC LIMIT {LONGEST_PAUSES}) p
    LEFT JOIN LATERAL (
        SELECT message FROM app.alarm
        WHERE started_at BETWEEN p.started_at - interval '1 minute' AND p.ended_at
          AND kind = 'fault' AND NOT flicker
        ORDER BY duration_s DESC NULLS LAST LIMIT 1
    ) a ON true
    ORDER BY p.seconds DESC
    """)

# A media divide pelos dias em que a moldadora trabalhou naquele dia da semana.
CELLS = text(f"""
    WITH records AS (
        SELECT machine, recorded_at::date AS day, extract(isodow FROM recorded_at)::int AS weekday,
               extract(hour FROM recorded_at)::int AS hour
        FROM app.mold_record WHERE {MOLD_FILTER}
    ), days AS (
        SELECT machine, weekday, count(DISTINCT day) AS days FROM records GROUP BY 1, 2
    )
    SELECT r.machine, r.weekday, r.hour,
           count(*)::float / m.records_per_mold / d.days AS molds_per_hour
    FROM records r JOIN days d USING (machine, weekday) JOIN app.machine m ON m.name = r.machine
    GROUP BY 1, 2, 3, m.records_per_mold, d.days, m.sort_order
    ORDER BY m.sort_order, 2, 3
    """)

RECIPES = text(f"""
    WITH used AS (
        SELECT *, extract(epoch FROM finished_at - started_at) AS cycle_s,
               row_number() OVER (
                   PARTITION BY recipe, mixer
                   ORDER BY (sand_target IS NULL), started_at DESC, source_id DESC
               ) AS recent
        FROM app.batch WHERE {BATCH_FILTER} AND recipe IS NOT NULL
    ), usage AS (
        SELECT recipe, mixer, count(*) AS batches, max(started_at) AS last_used_at,
               percentile_cont(0.5) WITHIN GROUP (ORDER BY cycle_s)
                   FILTER (WHERE cycle_s BETWEEN 1 AND 1800) AS typical_cycle_s
        FROM used GROUP BY 1, 2
    )
    SELECT u.*, r.sand_target AS sand, r.bentonite_target AS bentonite,
           r.imported_bentonite_target AS imported_bentonite, r.coal_target AS coal,
           r.dextrin_target AS dextrin, r.water_target AS water, r.dry_mix_s, r.wet_mix_s,
           r.discharge_s
    FROM usage u JOIN used r ON r.recipe = u.recipe AND r.mixer = u.mixer AND r.recent = 1
    ORDER BY sum(u.batches) OVER (PARTITION BY u.recipe) DESC, u.recipe, u.mixer
    """)

PARAMETERS = {
    "sand": "sand_target",
    "bentonite": "bentonite_target",
    "imported_bentonite": "imported_bentonite_target",
    "coal": "coal_target",
    "dextrin": "dextrin_target",
    "water": "water_target",
    "dry_mix": "dry_mix_s",
    "wet_mix": "wet_mix_s",
    "discharge": "discharge_s",
}
LAGS = ", ".join(
    f"lag({column}) OVER recipe_run AS before_{key}" for key, column in PARAMETERS.items()
)
VALUES = ", ".join(f"('{key}', before_{key}, {column})" for key, column in PARAMETERS.items())

RECIPE_CHANGES = text(f"""
    WITH runs AS (
        SELECT started_at, recipe, mixer, {", ".join(PARAMETERS.values())}, {LAGS}
        FROM app.batch WHERE {BATCH_FILTER} AND recipe IS NOT NULL
        WINDOW recipe_run AS (PARTITION BY recipe, mixer ORDER BY started_at, source_id)
    )
    SELECT started_at AS changed_at, recipe, mixer, v.parameter, v.before, v.after
    FROM runs CROSS JOIN LATERAL (VALUES {VALUES}) AS v (parameter, before, after)
    WHERE v.before IS NOT NULL AND v.after IS NOT NULL AND v.before <> v.after
    ORDER BY started_at DESC, recipe, mixer LIMIT {MAX_RECIPE_CHANGES}
    """)


class InsightRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find_flow(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> list[FlowLinkDto]:
        rows = self._read(FLOW, self._params(period, machines, mixers))
        return [FlowLinkDto(**row) for row in rows]

    def find_component_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[ComponentPointDto]:
        params = {**self._params(period, machines, mixers), "granularity": granularity}
        return [ComponentPointDto(**row) for row in self._read(COMPONENT_POINTS, params)]

    def find_pace(self, period: PeriodDto, machines: Sequence[str]) -> ProductionPaceDto:
        params = self._params(period, machines, ())
        return ProductionPaceDto(
            machines=tuple(MachinePaceDto(**row) for row in self._read(MACHINE_PACE, params)),
            cells=tuple(PaceCellDto(**row) for row in self._read(CELLS, params)),
            classes=tuple(PauseClassDto(**row) for row in self._read(PAUSE_CLASSES, params)),
            longest=tuple(PauseDto(**row) for row in self._read(LONGEST, params)),
        )

    def find_recipes(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> RecipesDto:
        params = self._params(period, machines, mixers)
        return RecipesDto(
            recipes=tuple(RecipeDto(**row) for row in self._read(RECIPES, params)),
            changes=tuple(RecipeChangeDto(**row) for row in self._read(RECIPE_CHANGES, params)),
        )

    @staticmethod
    def _params(
        period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> dict[str, Any]:
        return {"start": period.start, "end": period.end, **selection_params(machines, mixers)}

    def _read(self, query: TextClause, params: dict[str, Any]) -> Sequence[Mapping[Any, Any]]:
        with self._engine.connect() as connection:
            return connection.execute(query, params).mappings().all()
