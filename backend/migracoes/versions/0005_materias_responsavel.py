"""Cria o cadastro de matérias com responsável obrigatório."""

import sqlalchemy as sa
from alembic import op

revision = "0005_materias_responsavel"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "materias",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nome", sa.String(150), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("professor_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("ativo", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("professor_id", name="uq_materias_professor_id"),
    )


def downgrade() -> None:
    op.drop_table("materias")
