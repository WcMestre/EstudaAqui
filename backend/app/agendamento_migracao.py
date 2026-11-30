"""Auxiliar de migration: acrescenta `publicar_em` (timestamptz) à tabela de publicações de [2.3].

    from app.agendamento_migracao import adicionar_publicar_em, remover_publicar_em

    def upgrade():   adicionar_publicar_em(op, "publicacoes")
    def downgrade(): remover_publicar_em(op, "publicacoes")

Se a migration que CRIA a tabela já incluir
`sa.Column("publicar_em", sa.DateTime(timezone=True), nullable=True)`, não é preciso usá-lo.
"""

import sqlalchemy as sa
from alembic.operations import Operations


def adicionar_publicar_em(op: Operations, tabela: str) -> None:
    op.add_column(tabela, sa.Column("publicar_em", sa.DateTime(timezone=True), nullable=True))


def remover_publicar_em(op: Operations, tabela: str) -> None:
    op.drop_column(tabela, "publicar_em")
