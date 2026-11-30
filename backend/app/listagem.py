"""Peças reutilizáveis das listagens do administrador (issue [1.9]).

Uso típico numa rota (professores, matérias, turmas, alunos):

    @roteador.get("", response_model=Pagina[AlunoSaida])
    def listar_alunos(
        parametros: Annotated[ParametrosListagem, Depends()],
        sessao: Annotated[Session, Depends(obter_sessao)],
        _: Annotated[Usuario, Depends(exigir_papel("admin"))],
    ):
        consulta = aplicar_filtros(
            select(Aluno).join(Usuario),
            parametros,
            colunas_busca=[Usuario.nome, Usuario.email, Aluno.matricula],
            coluna_ativo=Usuario.ativo,
        )
        return paginar(sessao, consulta, parametros, ordenar_por=[Usuario.nome, Usuario.id])
"""

from collections.abc import Sequence
from enum import StrEnum
from typing import Annotated

from fastapi import Query
from pydantic import BaseModel
from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

TAMANHO_PADRAO = 20
TAMANHO_MAXIMO = 100


class Situacao(StrEnum):
    ATIVOS = "ativos"
    INATIVOS = "inativos"
    TODOS = "todos"


class ParametrosListagem:
    """Parâmetros padronizados de toda listagem: busca, ativo, pagina e tamanho."""

    def __init__(
        self,
        busca: Annotated[
            str | None,
            Query(max_length=100, description="Texto a procurar, sem diferenciar acentos."),
        ] = None,
        ativo: Annotated[Situacao, Query(description="ativos (padrão), inativos ou todos.")] = (
            Situacao.ATIVOS
        ),
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=TAMANHO_MAXIMO)] = TAMANHO_PADRAO,
    ) -> None:
        self.busca = (busca or "").strip() or None
        self.ativo = ativo
        self.pagina = pagina
        self.tamanho = tamanho


class Pagina[T](BaseModel):
    itens: list[T]
    total: int
    pagina: int
    tamanho: int


def _escapar_like(texto: str) -> str:
    """Faz `%` e `_` valerem como texto comum (e não como coringas do LIKE)."""
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def aplicar_filtros(
    consulta: Select,
    parametros: ParametrosListagem,
    *,
    colunas_busca: Sequence,
    coluna_ativo=None,
) -> Select:
    """Acrescenta a busca (contém, sem acento, sem diferenciar maiúsculas) e a situação.

    A busca usa `f_unaccent(coluna) ILIKE`, função criada pela migration 0005 e
    coberta pelos índices criados com `criar_indice_busca` (app/busca_indices.py).
    """
    if parametros.busca and colunas_busca:
        padrao = f"%{_escapar_like(parametros.busca)}%"
        consulta = consulta.where(
            or_(
                *[
                    func.f_unaccent(coluna).ilike(func.f_unaccent(padrao), escape="\\")
                    for coluna in colunas_busca
                ]
            )
        )
    if coluna_ativo is not None:
        if parametros.ativo == Situacao.ATIVOS:
            consulta = consulta.where(coluna_ativo.is_(True))
        elif parametros.ativo == Situacao.INATIVOS:
            consulta = consulta.where(coluna_ativo.is_(False))
    return consulta


def paginar(
    sessao: Session,
    consulta: Select,
    parametros: ParametrosListagem,
    *,
    ordenar_por: Sequence,
) -> dict:
    """Devolve {itens, total, pagina, tamanho}.

    `ordenar_por` é obrigatório e deve terminar numa coluna única (o id): sem
    ordem estável, a paginação repete ou perde itens entre uma página e outra.
    """
    total = sessao.scalar(select(func.count()).select_from(consulta.order_by(None).subquery()))
    itens = (
        sessao.scalars(
            consulta.order_by(*ordenar_por)
            .limit(parametros.tamanho)
            .offset((parametros.pagina - 1) * parametros.tamanho)
        )
        .unique()
        .all()
    )
    return {
        "itens": itens,
        "total": total or 0,
        "pagina": parametros.pagina,
        "tamanho": parametros.tamanho,
    }
