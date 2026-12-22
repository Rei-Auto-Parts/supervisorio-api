"""cria a view de alarmes e acrescenta os tempos de mistura as bateladas

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-22
"""

from importlib import import_module

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

BATCH_SELECT = import_module("infra.migrations.versions.0003_create_views").BATCH_SELECT
MIX_COLUMNS = """,
           r_tp_agua::numeric::float8 AS water_time_s,
           r_mistura_seca::numeric::float8 AS dry_mix_s,
           r_mistura_umida::numeric::float8 AS wet_mix_s,
           r_descarga::numeric::float8 AS discharge_s
    FROM public."""


def _select(mixer: str, table: str) -> str:
    select = BATCH_SELECT.replace("\n    FROM public.", MIX_COLUMNS)
    return str(select.format(mixer=mixer, table=table))


def upgrade() -> None:
    op.execute(
        "CREATE OR REPLACE VIEW app.batch AS "
        + _select("MT-1", "producao_mt1_db")
        + " UNION ALL "
        + _select("MT-2", "producao_mt2_db")
    )
    # O supervisorio grava uma linha quando o alarme liga e outra, com a mesma data de inicio,
    # quando normaliza. A view junta as duas numa ocorrencia so. `row_number` casa as que
    # ligaram no mesmo segundo. As colunas da particao deixam o filtro por data descer ate a tabela.
    op.execute("""
        CREATE VIEW app.alarm AS
        SELECT a.tag, a.message, a.alarm_group, a.kind, a.area, a.started_at, n.ended_at,
               extract(epoch FROM n.ended_at - a.started_at)::float8 AS duration_s,
               coalesce(n.ended_at - a.started_at < interval '1 second', false) AS flicker
        FROM (
            SELECT al_tag AS tag, trim(al_message) AS message, al_group AS alarm_group,
                   CASE WHEN al_priority = 1 THEN 'fault' ELSE 'warning' END AS kind,
                   CASE
                       WHEN al_message ~* 'MT-?1' THEN 'Misturador MT-1'
                       WHEN al_message ~* 'MT-?2' THEN 'Misturador MT-2'
                       WHEN al_message ~* 'FBO-?XII' THEN 'FBO-XII'
                       WHEN al_message ~* 'VICK' THEN 'VICK'
                       WHEN al_message ~* 'FBO' THEN 'FBO'
                       WHEN al_message ~* 'DOSADORA|BALAN' THEN 'Dosagem'
                       WHEN al_message ~* 'AREIA PREPARADA' THEN 'Areia preparada'
                       WHEN al_message ~* 'AREIA|SILO|MOEGA' THEN 'Areia de retorno'
                       ELSE 'Outros'
                   END AS area,
                   al_start_time AS started_at,
                   row_number() OVER (PARTITION BY al_tag, al_start_time) AS pair
            FROM public.alarmhistory WHERE al_active = 1
        ) a
        LEFT JOIN (
            SELECT al_tag AS tag, al_start_time AS started_at, al_norm_time AS ended_at,
                   row_number() OVER (
                       PARTITION BY al_tag, al_start_time ORDER BY al_norm_time
                   ) AS pair
            FROM public.alarmhistory WHERE al_active = 0 AND al_norm_time >= al_start_time
        ) n USING (tag, started_at, pair)
        """)


def downgrade() -> None:
    op.execute("DROP VIEW app.alarm")
    # As colunas novas de `app.batch` ficam: o Postgres nao remove coluna de view em uso.
