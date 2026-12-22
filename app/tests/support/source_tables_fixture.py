"""Cria as tabelas do sincronizador so no Postgres descartavel do compose, para dev e testes.

Em producao elas sao do sincronizador: a guarda abaixo recusa qualquer banco que nao seja o
servico `postgres` do compose. As colunas sao as que o sincronizador cria a partir da origem.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from sqlalchemy import Engine, text
from sqlalchemy.engine import make_url

from infra.init.migration_init import run_migrations
from infra.tools.database_tool import build_engine

COMPOSE_HOST = "postgres"

MOLD_COLUMNS = """
    id integer, time_stamp_inicio timestamp, time_stamp_fim timestamp, ciclo integer,
    qtd_molde integer, usuario text, synced_at timestamptz NOT NULL DEFAULT now()
"""
BATCH_COLUMNS = """
    id integer, data_inicio date, data_fim date, horario_inicio time, horario_fim time,
    ciclo integer, receita text, p_areia_retorno real, p_bentonita real, p_bentonita_imp real,
    p_carvao real, p_dextrina real, moldadora text, usuario text, r_areia_retorno real,
    r_bentonita real, r_bentonita_imp real, r_carvao real, r_dextrina real, r_ft_agua real,
    d_ft_agua real, r_tp_agua real, r_mistura_seca real, r_mistura_umida real, r_descarga real,
    synced_at timestamptz NOT NULL DEFAULT now()
"""
ALARM_DDL = """
    CREATE TABLE IF NOT EXISTS public.alarmhistory (
        al_start_time timestamp, al_tag text, al_message text, al_active integer,
        al_group integer, al_priority integer, al_norm_time timestamp, al_event_time timestamp,
        synced_at timestamptz NOT NULL DEFAULT now())
"""
MOLD_TABLES = {"FBO-XII": "producao_fboxii_db", "VICK": "producao_vick_db"}
BATCH_TABLES = {"MT-1": "producao_mt1_db", "MT-2": "producao_mt2_db"}

STATUS_DDL = """
    CREATE TABLE IF NOT EXISTS public.sincronizacao_status (
        tabela text PRIMARY KEY, ultima_tentativa timestamptz NOT NULL,
        ultimo_sucesso timestamptz, linhas_lidas integer, erro text)
"""

RECIPE = {
    "receita": "RECEITA FBO-XII",
    "p_areia_retorno": 485,
    "p_bentonita": 4,
    "p_bentonita_imp": 0,
    "p_carvao": 1.5,
    "p_dextrina": 0.3,
    "r_areia_retorno": 485,
    "r_bentonita": 4,
    "r_bentonita_imp": 0,
    "r_carvao": 1.5,
    "r_dextrina": 0.3,
    "r_ft_agua": 12.5,
    "d_ft_agua": 12.5,
    "r_tp_agua": 0,
    "r_mistura_seca": 0,
    "r_mistura_umida": 60,
    "r_descarga": 17,
}


def ensure_disposable(database_url: str) -> None:
    host = make_url(database_url).host
    if host != COMPOSE_HOST:
        raise RuntimeError(
            f"so roda no Postgres descartavel do compose ('{COMPOSE_HOST}'), nao em '{host}'"
        )


def create_source_tables(database_url: str) -> Engine:
    ensure_disposable(database_url)
    engine = build_engine(database_url)
    with engine.begin() as connection:
        for tables, columns, day in (
            (MOLD_TABLES, MOLD_COLUMNS, "time_stamp_inicio"),
            (BATCH_TABLES, BATCH_COLUMNS, "data_inicio"),
        ):
            for table in tables.values():
                connection.execute(text(f"CREATE TABLE IF NOT EXISTS public.{table} ({columns})"))
                connection.execute(
                    text(f"CREATE INDEX IF NOT EXISTS idx_{table} ON public.{table} ({day})")
                )
        connection.execute(text(STATUS_DDL))
        connection.execute(text(ALARM_DDL))
        connection.execute(
            text("CREATE INDEX IF NOT EXISTS idx_alarm ON public.alarmhistory (al_start_time)")
        )
    return engine


def build_test_engine(database_url: str) -> Engine:
    engine = create_source_tables(database_url)
    run_migrations(database_url)
    return engine


def clear_source_tables(engine: Engine) -> None:
    tables = [*MOLD_TABLES.values(), *BATCH_TABLES.values(), "sincronizacao_status", "alarmhistory"]
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE " + ", ".join(f"public.{name}" for name in tables)))


def insert_molds(engine: Engine, machine: str, *moments: datetime) -> None:
    with engine.begin() as connection:
        for moment in moments:
            connection.execute(
                text(
                    f"INSERT INTO public.{MOLD_TABLES[machine]} "
                    "(id, time_stamp_inicio, time_stamp_fim, ciclo, qtd_molde, usuario) "
                    "VALUES (1, :moment, :moment, 0, 1, 'OPERADOR')"
                ),
                {"moment": moment},
            )


def insert_batch(
    engine: Engine,
    mixer: str,
    started_at: datetime,
    machine: str = "FBO-XII",
    source_id: int = 1,
    **weights: Any,
) -> None:
    values: Mapping[str, Any] = {
        **RECIPE,
        **weights,
        "id": source_id,
        "data_inicio": started_at.date(),
        "data_fim": started_at.date(),
        "horario_inicio": started_at.time(),
        "horario_fim": started_at.time(),
        "moldadora": machine,
        "usuario": "OPERADOR",
    }
    columns = ", ".join(values)
    marks = ", ".join(f":{name}" for name in values)
    with engine.begin() as connection:
        connection.execute(
            text(f"INSERT INTO public.{BATCH_TABLES[mixer]} ({columns}) VALUES ({marks})"), values
        )


def insert_sync_status(
    engine: Engine, table: str, minutes_ago: int | None, error: str | None = None
) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO public.sincronizacao_status VALUES (:table, now(), "
                "now() - make_interval(mins => CAST(:minutes AS integer)), 1, :error)"
            ),
            {"table": table, "minutes": minutes_ago, "error": error},
        )


def insert_alarm(
    engine: Engine,
    message: str,
    started_at: datetime,
    ended_at: datetime | None = None,
    priority: int = 1,
    tag: str | None = None,
) -> None:
    """Como o supervisorio: uma linha ao ligar e outra, com o mesmo inicio, ao normalizar."""
    rows = [(1, None)] if ended_at is None else [(1, None), (0, ended_at)]
    with engine.begin() as connection:
        for active, norm_time in rows:
            connection.execute(
                text(
                    "INSERT INTO public.alarmhistory (al_start_time, al_tag, al_message, "
                    "al_active, al_group, al_priority, al_norm_time, al_event_time) VALUES "
                    "(:start, :tag, :message, :active, 1, :priority, :norm, :event)"
                ),
                {
                    "start": started_at,
                    "tag": tag or message,
                    "message": message,
                    "active": active,
                    "priority": priority,
                    "norm": norm_time,
                    "event": norm_time or started_at,
                },
            )
