from __future__ import annotations

from sqlalchemy import Engine, text

from core.domain.dtos.sync_table_dto import SyncTableDto

TABLE_EXISTS = text("SELECT to_regclass('public.sincronizacao_status') IS NOT NULL")
# Unica conversao de fuso da API: `ultimo_sucesso` e o unico campo que o banco guarda com fuso.
FIND = text("""
    SELECT tabela AS "table",
           ultimo_sucesso AT TIME ZONE 'America/Sao_Paulo' AS last_success_at,
           floor(extract(epoch FROM now() - ultimo_sucesso) / 60)::int AS minutes_since_success,
           erro IS NOT NULL AS has_error
    FROM public.sincronizacao_status ORDER BY tabela
    """)


class SyncStatusRepository:
    """Le o que o sincronizador grava a cada ciclo."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find_tables(self) -> list[SyncTableDto]:
        with self._engine.connect() as connection:
            if not connection.execute(TABLE_EXISTS).scalar_one():
                return []
            rows = connection.execute(FIND).mappings().all()
        return [SyncTableDto(**row) for row in rows]
