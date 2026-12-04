"""Adiciona usuarios.matricula (única, só para alunos). Issue [1.7]."""

import sqlalchemy as sa
from alembic import op

revision = "0006_alunos_matricula"
down_revision = "0005_materias_responsavel"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("usuarios", sa.Column("matricula", sa.String(30), nullable=True))
    op.create_unique_constraint("usuarios_matricula_key", "usuarios", ["matricula"])
    op.create_check_constraint(
        "matricula_so_de_aluno", "usuarios", "papel = 'aluno' OR matricula IS NULL"
    )


def downgrade() -> None:
    op.drop_constraint("matricula_so_de_aluno", "usuarios", type_="check")
    op.drop_constraint("usuarios_matricula_key", "usuarios", type_="unique")
    op.drop_column("usuarios", "matricula")
