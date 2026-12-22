from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import Engine, text

from adapters.repositories.machine_filter import BATCH_FILTER, MOLD_FILTER, selection_params
from core.domain.constants.granularity_constants import Granularity
from core.domain.dtos.consumption_point_dto import ConsumptionPointDto
from core.domain.dtos.machine_dto import MachineDto
from core.domain.dtos.machine_totals_dto import MachineTotalsDto
from core.domain.dtos.options_dto import OptionsDto
from core.domain.dtos.period_dto import PeriodDto
from core.domain.dtos.period_totals_dto import PeriodTotalsDto

VALID_SAND = (
    "CASE WHEN sand_actual BETWEEN (SELECT min_valid FROM app.component WHERE code = 'sand') "
    "AND (SELECT max_valid FROM app.component WHERE code = 'sand') THEN sand_actual END"
)

# As datas saem das tabelas, e nao das views, para usar os indices do sincronizador.
OPTIONS_DATES = text("""
    SELECT least(
               (SELECT min(time_stamp_inicio)::date FROM public.producao_fboxii_db),
               (SELECT min(time_stamp_inicio)::date FROM public.producao_vick_db),
               (SELECT min(data_inicio) FROM public.producao_mt1_db),
               (SELECT min(data_inicio) FROM public.producao_mt2_db)
           ) AS first_date,
           greatest(
               (SELECT max(time_stamp_inicio)::date FROM public.producao_fboxii_db),
               (SELECT max(time_stamp_inicio)::date FROM public.producao_vick_db),
               (SELECT max(data_inicio) FROM public.producao_mt1_db),
               (SELECT max(data_inicio) FROM public.producao_mt2_db)
           ) AS last_date
    """)
MACHINES = text("SELECT name, active FROM app.machine ORDER BY sort_order")

TOTALS = text(f"""
    WITH molds AS (
        SELECT machine, count(*) AS records FROM app.mold_record WHERE {MOLD_FILTER} GROUP BY 1
    ), batches AS (
        SELECT machine, count(*) AS batches, sum({VALID_SAND}) AS sand_kg
        FROM app.batch WHERE {BATCH_FILTER} GROUP BY 1
    )
    SELECT m.name AS machine,
           coalesce(molds.records, 0)::float / m.records_per_mold AS molds,
           coalesce(batches.batches, 0) AS batches,
           coalesce(batches.sand_kg, 0)::float AS sand_kg
    FROM app.machine m
    LEFT JOIN molds ON molds.machine = m.name
    LEFT JOIN batches ON batches.machine = m.name
    WHERE m.name = ANY(CASE WHEN cardinality(CAST(:machines AS text[])) > 0
                            THEN CAST(:machines AS text[])
                            ELSE ARRAY(SELECT name FROM app.machine WHERE active) END)
    ORDER BY m.sort_order
    """)

ACTIVE_DAYS = text(f"""
    SELECT count(*) FROM (
        SELECT recorded_at::date AS day FROM app.mold_record WHERE {MOLD_FILTER}
        UNION
        SELECT batch_date FROM app.batch WHERE {BATCH_FILTER}
    ) AS days
    """)

POINTS = text(f"""
    WITH molds AS (
        SELECT date_trunc(:granularity, recorded_at)::date AS bucket, machine, count(*) AS records
        FROM app.mold_record WHERE {MOLD_FILTER} GROUP BY 1, 2
    ), batches AS (
        SELECT date_trunc(:granularity, batch_date)::date AS bucket, machine,
               count(*) AS batches, sum({VALID_SAND}) AS sand_kg
        FROM app.batch WHERE {BATCH_FILTER} GROUP BY 1, 2
    )
    SELECT bucket, m.name AS machine,
           coalesce(molds.records, 0)::float / m.records_per_mold AS molds,
           coalesce(batches.batches, 0) AS batches,
           coalesce(batches.sand_kg, 0)::float AS sand_kg
    FROM molds FULL JOIN batches USING (bucket, machine)
    JOIN app.machine m ON m.name = machine
    ORDER BY m.sort_order, bucket
    """)


class ProductionRepository:
    """Moldes e areia por moldadora, sempre pelas views do schema `app`."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find_options(self) -> OptionsDto:
        with self._engine.connect() as connection:
            dates = connection.execute(OPTIONS_DATES).mappings().one()
            machines = connection.execute(MACHINES).mappings().all()
        return OptionsDto(
            first_date=dates["first_date"],
            last_date=dates["last_date"],
            machines=tuple(MachineDto(row["name"], row["active"]) for row in machines),
            mixers=("MT-1", "MT-2"),
        )

    def find_totals(
        self, period: PeriodDto, machines: Sequence[str], mixers: Sequence[str]
    ) -> PeriodTotalsDto:
        params = {
            "start": period.start,
            "end": period.end,
            **selection_params(machines, mixers),
        }
        with self._engine.connect() as connection:
            rows = connection.execute(TOTALS, params).mappings().all()
            active_days = int(connection.execute(ACTIVE_DAYS, params).scalar_one())
        return PeriodTotalsDto(period, active_days, tuple(MachineTotalsDto(**row) for row in rows))

    def find_points(
        self,
        period: PeriodDto,
        granularity: Granularity,
        machines: Sequence[str],
        mixers: Sequence[str],
    ) -> list[ConsumptionPointDto]:
        params = {
            "start": period.start,
            "end": period.end,
            "granularity": granularity,
            **selection_params(machines, mixers),
        }
        with self._engine.connect() as connection:
            rows = connection.execute(POINTS, params).mappings().all()
        return [ConsumptionPointDto(**row) for row in rows]
