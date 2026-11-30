"""Busca sem acento: extensões, função f_unaccent e índices em usuarios (issue [1.9]).

Professores e alunos são usuários, então nome e e-mail já ficam pesquisáveis.
As demais tabelas (matérias, turmas...) criam os próprios índices, com
`criar_indice_busca`, nas migrations das issues que as criam.

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-28
"""

from alembic import op

from app.busca_indices import criar_indice_busca, remover_indice_busca

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    # unaccent() é STABLE e não pode ser usada em índice; este invólucro é IMMUTABLE.
    op.execute(
        """
        CREATE OR REPLACE FUNCTION f_unaccent(text) RETURNS text
        AS $$ SELECT public.unaccent('public.unaccent', $1) $$
        LANGUAGE sql IMMUTABLE PARALLEL SAFE STRICT
        """
    )
    criar_indice_busca(op, "usuarios", "nome")
    criar_indice_busca(op, "usuarios", "email")


def downgrade() -> None:
    remover_indice_busca(op, "usuarios", "email")
    remover_indice_busca(op, "usuarios", "nome")
    op.execute("DROP FUNCTION IF EXISTS f_unaccent(text)")
