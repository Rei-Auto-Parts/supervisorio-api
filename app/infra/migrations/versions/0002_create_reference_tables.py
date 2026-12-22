"""cria as tabelas de configuracao: moldadoras e componentes da areia

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-22
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE app.machine (
            name             text PRIMARY KEY,
            records_per_mold integer NOT NULL CHECK (records_per_mold > 0),
            active           boolean NOT NULL,
            sort_order       integer NOT NULL
        )
        """)
    # A VICK grava um registro por lado do molde: dois registros sao um molde.
    op.execute("""
        INSERT INTO app.machine (name, records_per_mold, active, sort_order) VALUES
            ('FBO-XII', 1, true, 1),
            ('VICK', 2, true, 2),
            ('FBO', 1, false, 3)
        """)
    # Leitura fora de [min_valid, max_valid] e falha de balanca (ha -100 e 165 na origem) e
    # fica fora das contas. A origem nunca e alterada.
    op.execute("""
        CREATE TABLE app.component (
            code       text PRIMARY KEY,
            name       text NOT NULL,
            unit       text NOT NULL,
            min_valid  float8 NOT NULL,
            max_valid  float8 NOT NULL,
            sort_order integer NOT NULL,
            CHECK (min_valid < max_valid)
        )
        """)
    op.execute("""
        INSERT INTO app.component (code, name, unit, min_valid, max_valid, sort_order) VALUES
            ('sand', 'Areia de retorno', 'kg', 100, 700, 1),
            ('bentonite', 'Bentonita', 'kg', 0, 20, 2),
            ('imported_bentonite', 'Bentonita importada', 'kg', 0, 20, 3),
            ('coal', 'Carvão', 'kg', 0, 20, 4),
            ('dextrin', 'Dextrina', 'kg', 0, 10, 5),
            ('water', 'Água', '', 0, 50, 6)
        """)


def downgrade() -> None:
    op.execute("DROP TABLE app.component")
    op.execute("DROP TABLE app.machine")
