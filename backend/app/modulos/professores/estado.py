"""Estado adicional da conta até a integração com a autenticação definitiva."""

from dataclasses import dataclass

import sqlalchemy as sa
from alembic.operations import Operations
from sqlalchemy.orm import Session

INDICE_EMAIL = "uq_usuarios_email_sem_caixa"

# A projeção não muda o modelo Usuario usado pelo login atual. Assim a main
# continua consultando usuarios antes de a revisão desta entrega ser aplicada.
# Ao integrar a #7, ler estas colunas também na validação do JWT e em /auth/eu.
estado_conta = sa.table(
    "usuarios",
    sa.column("id", sa.Integer),
    sa.column("troca_senha_obrigatoria", sa.Boolean),
    sa.column("versao_sessao", sa.Integer),
)


@dataclass(frozen=True)
class EstadoConta:
    troca_senha_obrigatoria: bool
    versao_sessao: int


def ler_estado_conta(sessao: Session, usuario_id: int) -> EstadoConta | None:
    """Usar no login e na validação do JWT assim que a revisão estiver aplicada."""
    linha = sessao.execute(
        sa.select(estado_conta.c.troca_senha_obrigatoria, estado_conta.c.versao_sessao).where(
            estado_conta.c.id == usuario_id
        )
    ).one_or_none()
    if linha is None:
        return None
    return EstadoConta(linha.troca_senha_obrigatoria, linha.versao_sessao)


def adicionar_estado(operacoes: Operations) -> None:
    """Chamar no upgrade de uma revisão ligada ao head vigente na integração."""
    # O índice falha na transação da migração se houver e-mails legados
    # equivalentes. Resolver os conflitos explicitamente antes de reaplicar.
    operacoes.create_index(INDICE_EMAIL, "usuarios", [sa.text("lower(email)")], unique=True)
    operacoes.add_column(
        "usuarios",
        sa.Column("troca_senha_obrigatoria", sa.Boolean, server_default=sa.false(), nullable=False),
    )
    operacoes.add_column(
        "usuarios", sa.Column("versao_sessao", sa.Integer, server_default="0", nullable=False)
    )


def remover_estado(operacoes: Operations) -> None:
    operacoes.drop_column("usuarios", "versao_sessao")
    operacoes.drop_column("usuarios", "troca_senha_obrigatoria")
    operacoes.drop_index(INDICE_EMAIL, table_name="usuarios")
