from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from sqlalchemy import Engine, TextClause, text

from core.domain.constants.alarm_constants import OPEN_ALARMS_SIZE, RANKING_SIZE
from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.alarms_dto import (
    AlarmAreaDto,
    AlarmCellDto,
    AlarmPointDto,
    AlarmRankDto,
    AlarmTotalsDto,
    OpenAlarmDto,
)
from core.domain.dtos.period_dto import PeriodDto

IN_PERIOD = "started_at >= CAST(:start AS date) AND started_at < CAST(:end AS date) + 1"
IN_AREA = "(cardinality(CAST(:areas AS text[])) = 0 OR area = ANY(CAST(:areas AS text[])))"
FAULT_MINUTES = "coalesce(sum(duration_s) FILTER (WHERE kind = 'fault'), 0) / 60 AS fault_minutes"
COUNTS = """count(*) FILTER (WHERE kind = 'fault') AS faults,
           count(*) FILTER (WHERE kind = 'warning') AS warnings"""

TOTALS = text(f"""
    SELECT count(*) FILTER (WHERE kind = 'fault' AND NOT flicker) AS faults,
           count(*) FILTER (WHERE kind = 'warning' AND NOT flicker) AS warnings,
           count(*) FILTER (WHERE flicker) AS flickers, {FAULT_MINUTES}
    FROM app.alarm WHERE {IN_PERIOD} AND {IN_AREA}
    """)
AREAS = text(f"""
    SELECT area, {COUNTS}, {FAULT_MINUTES}
    FROM app.alarm WHERE {IN_PERIOD} AND NOT flicker GROUP BY area
    ORDER BY faults DESC, warnings DESC, area
    """)
RANKING = text(f"""
    SELECT tag, max(message) AS message, min(kind) AS kind, min(area) AS area,
           count(*) AS occurrences, coalesce(sum(duration_s), 0) / 60 AS minutes,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY duration_s) AS typical_s,
           max(started_at) AS last_at
    FROM app.alarm WHERE {IN_PERIOD} AND {IN_AREA} AND NOT flicker
    GROUP BY tag ORDER BY occurrences DESC, tag LIMIT {RANKING_SIZE}
    """)
CELLS = text(f"""
    SELECT extract(isodow FROM started_at)::int AS weekday,
           extract(hour FROM started_at)::int AS hour, count(*) AS faults
    FROM app.alarm WHERE {IN_PERIOD} AND {IN_AREA} AND kind = 'fault' AND NOT flicker
    GROUP BY 1, 2 ORDER BY 1, 2
    """)
OPEN = text(f"""
    SELECT tag, message, kind, area, started_at FROM (
        SELECT DISTINCT ON (tag) * FROM app.alarm WHERE {IN_PERIOD} AND {IN_AREA}
        ORDER BY tag, started_at DESC, ended_at DESC NULLS FIRST
    ) AS latest
    WHERE ended_at IS NULL ORDER BY kind, started_at DESC, tag LIMIT {OPEN_ALARMS_SIZE}
    """)
POINTS = text(f"""
    SELECT date_trunc(:granularity, started_at)::date AS bucket, {COUNTS}, {FAULT_MINUTES}
    FROM app.alarm
    WHERE {IN_PERIOD} AND {IN_AREA} AND NOT flicker AND (CAST(:tag AS text) IS NULL OR tag = :tag)
    GROUP BY 1 ORDER BY 1
    """)


class AlarmRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find_totals(self, period: PeriodDto, areas: Sequence[str]) -> AlarmTotalsDto:
        return AlarmTotalsDto(period=period, **self._read(TOTALS, period, areas)[0])

    def find_areas(self, period: PeriodDto) -> list[AlarmAreaDto]:
        return [AlarmAreaDto(**row) for row in self._read(AREAS, period, None)]

    def find_ranking(self, period: PeriodDto, areas: Sequence[str]) -> list[AlarmRankDto]:
        return [AlarmRankDto(**row) for row in self._read(RANKING, period, areas)]

    def find_cells(self, period: PeriodDto, areas: Sequence[str]) -> list[AlarmCellDto]:
        return [AlarmCellDto(**row) for row in self._read(CELLS, period, areas)]

    def find_open(self, period: PeriodDto, areas: Sequence[str]) -> list[OpenAlarmDto]:
        return [OpenAlarmDto(**row) for row in self._read(OPEN, period, areas)]

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        areas: Sequence[str],
        tag: str | None,
    ) -> list[AlarmPointDto]:
        rows = self._read(POINTS, period, areas, granularity=granularity, tag=tag)
        return [AlarmPointDto(**row) for row in rows]

    def _read(
        self, query: TextClause, period: PeriodDto, areas: Sequence[str] | None, **extra: str | None
    ) -> Sequence[Mapping[Any, Any]]:
        params: dict[str, Any] = {"start": period.start, "end": period.end, **extra}
        if areas is not None:
            params["areas"] = list(areas)
        with self._engine.connect() as connection:
            return connection.execute(query, params).mappings().all()
