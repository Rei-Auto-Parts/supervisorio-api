#!/usr/bin/env python3
"""Preenche o Postgres descartavel do compose com producao inventada, para ver as telas.

Uso:
    seed_dev.py [AAAA-MM-DD]

Gera de 02/02/2026 ate a data informada (padrao: ontem). Apaga o que houver nas tabelas do banco
de desenvolvimento; recusa qualquer outro banco.
"""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta

from sqlalchemy import text

from tests.support.source_tables_fixture import (
    BATCH_TABLES,
    MOLD_TABLES,
    build_test_engine,
    clear_source_tables,
    insert_sync_status,
)

FIRST_DAY = date(2026, 2, 2)
RECORDS_PER_DAY = {"FBO-XII": 1050, "VICK": 620}

# Domingo sem producao; o seno faz o volume variar de um dia para o outro.
MOLDS = """
    INSERT INTO public.{table} (id, time_stamp_inicio, time_stamp_fim, ciclo, qtd_molde, usuario)
    SELECT n, moment, moment, 0, 1, 'OPERADOR' FROM (
        SELECT n, day + n * interval '80 seconds' * 1050 / :per_day
               + interval '40 minutes' * (n / 180)
               + interval '9 minutes' * ((n + extract(doy FROM day)::int * 37 % 97) / 97) AS moment
        FROM generate_series(CAST(:first AS timestamp), CAST(:last AS timestamp), '1 day') AS day,
             generate_series(1, (:per_day * (0.85 + 0.15 * sin(extract(doy FROM day))))::int) AS n
        WHERE extract(isodow FROM day) < 7
    ) AS generated
"""
BATCHES = """
    INSERT INTO public.{table} (
        id, data_inicio, data_fim, horario_inicio, horario_fim, ciclo, receita, p_areia_retorno,
        p_bentonita, p_bentonita_imp, p_carvao, p_dextrina, moldadora, usuario, r_areia_retorno,
        r_bentonita, r_bentonita_imp, r_carvao, r_dextrina, r_ft_agua, d_ft_agua, r_mistura_seca,
        r_mistura_umida, r_descarga)
    SELECT n, day::date, day::date, (day + n * interval '6 minutes')::time,
           (day + n * interval '6 minutes' + interval '2 minutes')::time, n, 'RECEITA ' || machine,
           CASE WHEN n % 97 = 0 THEN -2.2
                ELSE round((490 + :drift * extract(month FROM day) + 14 * random())::numeric, 1)
           END,
           round((bentonite + 0.3 * random() - 0.05)::numeric, 1), 0,
           round((1.5 + 0.2 * random() - 0.05)::numeric, 1),
           round((0.3 + 0.2 * random() - 0.05)::numeric, 1), machine, 'OPERADOR',
           CASE WHEN day < '2026-10-20' THEN 500 ELSE 485 END, bentonite, 0,
           CASE WHEN extract(month FROM day)::int % 3 = 0 THEN 2 ELSE 1.5 END, 0.3, 12.5,
           round((12.4 + 0.3 * random())::numeric, 1), 0,
           CASE WHEN extract(day FROM day) < 15 THEN 60 ELSE 80 END, 17
    FROM generate_series(CAST(:first AS timestamp), CAST(:last AS timestamp), '1 day') AS day,
         generate_series(1, 225) AS n,
         LATERAL (SELECT CASE WHEN n % 2 = 0 THEN 'VICK' ELSE 'FBO-XII' END AS machine,
                         CASE WHEN n % 2 = 0 THEN 5 ELSE 4 END AS bentonite) AS chosen
    WHERE extract(isodow FROM day) < 7
"""

# Mensagens no formato do supervisorio; a chance decide quantas vezes por dia cada uma aparece.
ALARMS = """
    INSERT INTO public.alarmhistory (al_start_time, al_tag, al_message, al_active, al_group,
                                     al_priority, al_norm_time, al_event_time)
    WITH raised AS (
        SELECT day + random() * interval '22 hours' AS started_at, tag, message, priority,
               typical * (0.3 + 2 * random()) * interval '1 second' AS lasted
        FROM generate_series(CAST(:first AS timestamp), CAST(:last AS timestamp), '1 day') AS day,
             (VALUES
                ('A1', 'NÍVEL ALTO SILO 2 AREIA DE RETORNO', 0, 8, 61),
                ('A2', 'NÍVEL ALTO SILO 1 AREIA DE RETORNO', 0, 6, 116),
                ('A3',
                 'DISJUNTOR MOTOR Q60 ELEVADOR DE CANECAS EC-3 AREIA DE RETORNO VICK DESARMADO',
                 1, 4, 49),
                ('A4', 'FALHA ELEVADOR DO JATO DA FBO-XII', 1, 2, 38),
                ('A5', 'FALHA ESTEIRA DO JATO DA FBO-XII', 1, 1, 273),
                ('A6', 'FALHA TEMPO EXCESSIVO ROSCA DOSADORA RD-3 CARVÃO LIGADO', 1, 1, 747),
                ('A7', 'TAMPA DE PROTEÇÃO DO MISTURADOR MT-2 ABERTA', 0, 2, 400),
                ('A8',
                 'DISJUNTOR MOTOR Q41 TRANSPORTADOR DE CORREIA TC-1 AREIA PREPARADA DESARMADO',
                 1, 5, 0)
             ) AS kinds (tag, message, priority, per_day, typical),
             generate_series(1, per_day)
        WHERE extract(isodow FROM day) < 7
    ), stamped AS (SELECT *, date_trunc('second', started_at) AS at FROM raised)
    SELECT at, tag, message, active, 1, priority,
           CASE WHEN active = 0 THEN date_trunc('second', at + lasted) END, at
    FROM stamped, (VALUES (1), (0)) AS states (active)
"""


def main() -> int:
    last = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today() - timedelta(1)
    engine = build_test_engine(os.environ["DATABASE_URL"])
    clear_source_tables(engine)
    period = {"first": FIRST_DAY, "last": last}
    with engine.begin() as connection:
        for machine, table in MOLD_TABLES.items():
            params = {**period, "per_day": RECORDS_PER_DAY[machine]}
            connection.execute(text(MOLDS.format(table=table)), params)
        for drift, table in enumerate(BATCH_TABLES.values()):
            connection.execute(text(BATCHES.format(table=table)), {**period, "drift": drift * 1.5})
        connection.execute(text(ALARMS), period)
    for table in [*MOLD_TABLES.values(), *BATCH_TABLES.values()]:
        insert_sync_status(engine, table, 4)
    print(f"producao inventada de {FIRST_DAY} a {last}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
