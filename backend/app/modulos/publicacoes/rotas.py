from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.autenticacao.csrf import verificar_origem
from app.modulos.publicacoes import servico
from app.modulos.publicacoes.schemas import DadosPublicacao, Publicacao
from app.modulos.publicacoes.servico import ContextoPublicacao, ValidadorTopico

Banco = Annotated[Session, Depends(obter_sessao)]


def criar_rotas_publicacoes(
    materia_do_professor: Callable[..., ContextoPublicacao], validar_topico: ValidadorTopico
) -> APIRouter:
    """Conectar à #14 e à #15 antes de registrar o roteador.

    A dependência da #14 deve proteger o papel, extrair a matéria do professor
    autenticado e confirmar que ela existe. A consulta da #15 valida o tópico
    na mesma sessão da escrita e nunca aceita um tópico de outra matéria.
    """
    rotas = APIRouter(prefix="/api/v1/professor/publicacoes", tags=["publicações"])
    contexto = Depends(materia_do_professor)
    mutacao = [Depends(verificar_origem)]

    @rotas.get("", response_model=list[Publicacao])
    def listar(sessao: Banco, materia: Annotated[ContextoPublicacao, contexto]) -> list[Publicacao]:
        return servico.listar_publicacoes(sessao, materia)

    @rotas.post("", response_model=Publicacao, status_code=201, dependencies=mutacao)
    def criar(
        dados: DadosPublicacao, sessao: Banco, materia: Annotated[ContextoPublicacao, contexto]
    ) -> Publicacao:
        publicacao = servico.criar_publicacao(sessao, materia, dados, validar_topico)
        sessao.commit()
        return publicacao

    @rotas.put("/{publicacao_id}", response_model=Publicacao, dependencies=mutacao)
    def editar(
        publicacao_id: Annotated[int, Path(gt=0)],
        dados: DadosPublicacao,
        sessao: Banco,
        materia: Annotated[ContextoPublicacao, contexto],
    ) -> Publicacao:
        publicacao = servico.editar_publicacao(
            sessao, materia, publicacao_id, dados, validar_topico
        )
        sessao.commit()
        return publicacao

    return rotas
