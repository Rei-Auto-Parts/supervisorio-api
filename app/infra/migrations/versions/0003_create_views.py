"""cria as views que tratam os dados do supervisorio

As regras de negocio moram aqui, uma unica vez: molde da VICK, uniao dos misturadores e
leituras validas. As tabelas `public.*` sao do sincronizador e so sao lidas.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-22
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

# `real` passa por `numeric` para 0.3 continuar 0.3, e volta a `float8`, bem mais rapido de somar.
BATCH_SELECT = """
    SELECT '{mixer}'::text AS mixer,
           id AS source_id,
           data_inicio AS batch_date,
           data_inicio + horario_inicio AS started_at,
           data_fim + horario_fim AS finished_at,
           NULLIF(trim(receita), '') AS recipe,
           moldadora AS machine,
           p_areia_retorno::numeric::float8 AS sand_actual,
           r_areia_retorno::numeric::float8 AS sand_target,
           p_bentonita::numeric::float8 AS bentonite_actual,
           r_bentonita::numeric::float8 AS bentonite_target,
           p_bentonita_imp::numeric::float8 AS imported_bentonite_actual,
           r_bentonita_imp::numeric::float8 AS imported_bentonite_target,
           p_carvao::numeric::float8 AS coal_actual,
           r_carvao::numeric::float8 AS coal_target,
           p_dextrina::numeric::float8 AS dextrin_actual,
           r_dextrina::numeric::float8 AS dextrin_target,
           d_ft_agua::numeric::float8 AS water_actual,
           r_ft_agua::numeric::float8 AS water_target
    FROM public.{table}
"""


def upgrade() -> None:
    op.execute("""
        CREATE VIEW app.mold_record AS
        SELECT 'FBO-XII'::text AS machine, time_stamp_inicio AS recorded_at
        FROM public.producao_fboxii_db
        UNION ALL
        SELECT 'VICK'::text, time_stamp_inicio
        FROM public.producao_vick_db
        """)
    op.execute(
        "CREATE VIEW app.batch AS "
        + BATCH_SELECT.format(mixer="MT-1", table="producao_mt1_db")
        + " UNION ALL "
        + BATCH_SELECT.format(mixer="MT-2", table="producao_mt2_db")
    )
    # Uma linha por componente de cada batelada, ja com leitura invalida e receita ausente em NULL.
    op.execute("""
        CREATE VIEW app.batch_component AS
        SELECT b.mixer, b.source_id, b.batch_date, b.machine, c.code AS component,
               CASE WHEN v.actual BETWEEN c.min_valid AND c.max_valid THEN v.actual END AS actual,
               CASE WHEN v.target > 0 AND v.target BETWEEN c.min_valid AND c.max_valid
                    THEN v.target END AS target,
               v.actual IS NOT NULL AND v.actual NOT BETWEEN c.min_valid AND c.max_valid AS ignored
        FROM app.batch b
        CROSS JOIN LATERAL (VALUES
            ('sand', b.sand_actual, b.sand_target),
            ('bentonite', b.bentonite_actual, b.bentonite_target),
            ('imported_bentonite', b.imported_bentonite_actual, b.imported_bentonite_target),
            ('coal', b.coal_actual, b.coal_target),
            ('dextrin', b.dextrin_actual, b.dextrin_target),
            ('water', b.water_actual, b.water_target)
        ) AS v (code, actual, target)
        JOIN app.component c ON c.code = v.code
        """)


def downgrade() -> None:
    op.execute("DROP VIEW app.batch_component")
    op.execute("DROP VIEW app.batch")
    op.execute("DROP VIEW app.mold_record")
