"""Tabela preparada fora da metadata global até a existência de matérias e tópicos."""

import sqlalchemy as sa
from alembic.operations import Operations

_metadata = sa.MetaData()
# As FKs são adicionadas na revisão ativada, usando as tabelas reais da #14/#15.
# Declarar só a tabela própria aqui permite testar as consultas sem inventar
# tabelas ou substituir os modelos mantidos pelos demais responsáveis.
publicacoes = sa.Table(
    "publicacoes",
    _metadata,
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("materia_id", sa.Integer(), nullable=False, index=True),
    sa.Column("topico_id", sa.Integer(), nullable=True),
    sa.Column("tipo", sa.String(20), nullable=False),
    sa.Column("titulo", sa.String(150), nullable=False),
    sa.Column("descricao", sa.Text(), nullable=True),
    sa.Column("conteudo", sa.Text(), nullable=True),
    sa.Column("url", sa.Text(), nullable=True),
    sa.Column("visivel", sa.Boolean(), nullable=False, server_default=sa.true()),
    sa.Column("publicar_em", sa.DateTime(timezone=True), nullable=True),
    sa.Column("ordem", sa.Integer(), nullable=False, server_default="0"),
    sa.Column("criado_por", sa.Integer(), nullable=False),
    # O painel do aluno (#23) mostra a data, e Novidades (#26) usa criado_em
    # como referência quando publicar_em não foi definido.
    sa.Column(
        "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    ),
    sa.Column(
        "atualizado_em",
        sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
    ),
    sa.CheckConstraint("tipo in ('aviso', 'link', 'arquivo', 'video')", name="ck_publicacoes_tipo"),
)

_VINCULOS = (
    ("fk_publicacoes_materia", "materia_id", "materias", None),
    ("fk_publicacoes_topico", "topico_id", "topicos", "SET NULL"),
    ("fk_publicacoes_autor", "criado_por", "usuarios", None),
)


def registrar_modelo_publicacoes(metadata: sa.MetaData) -> sa.Table:
    """Importar após os modelos reais para o Alembic reconhecer os três vínculos."""
    if publicacoes.key in metadata.tables:
        return metadata.tables[publicacoes.key]
    tabela = publicacoes.to_metadata(metadata)
    for nome, coluna, destino, ao_excluir in _VINCULOS:
        tabela.append_constraint(
            sa.ForeignKeyConstraint([coluna], [f"{destino}.id"], name=nome, ondelete=ao_excluir)
        )
    return tabela


def criar_tabela_publicacoes(operacoes: Operations) -> None:
    # A ordem preserva o contrato para #17/#18/#19/#21: cada uma acrescenta
    # comportamento sobre a mesma publicação. O tópico pode ser removido e
    # seu conteúdo passa a "Geral"; a matéria e o autor são vínculos obrigatórios.
    conexao = operacoes.get_bind()
    publicacoes.create(conexao)
    for nome, coluna, destino, ao_excluir in _VINCULOS:
        operacoes.create_foreign_key(
            nome, "publicacoes", destino, [coluna], ["id"], ondelete=ao_excluir
        )
