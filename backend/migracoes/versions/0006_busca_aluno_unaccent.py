"""Habilita comparação de texto sem acentos nas buscas de conteúdo."""

from alembic import op

revision = "0006_busca_aluno_unaccent"
down_revision = "0005_materias_responsavel"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")


def downgrade() -> None:
    # Extensão compartilhada, que pode ter sido instalada por outra entrega.
    pass
