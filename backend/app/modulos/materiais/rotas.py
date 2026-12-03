from collections.abc import Callable
from pathlib import Path as Caminho
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.materiais.arquivos import (
    ArquivoAutorizado,
    arquivo_nao_encontrado,
    responder_arquivo,
)
from app.modulos.usuarios.modelos import Usuario

ConsultaArquivoAluno = Callable[[Session, int, int], ArquivoAutorizado | None]
Banco = Annotated[Session, Depends(obter_sessao)]


def criar_rota_arquivo_aluno(
    exigir_aluno: Callable[..., Usuario],
    consultar_arquivo: ConsultaArquivoAluno,
    raiz_armazenamento: Caminho,
) -> APIRouter:
    """Registrar com a autorização da #7 e a consulta e o storage reais.

    A consulta verifica, numa só operação, arquivo → publicação → turma do
    aluno e aplica os filtros de visibilidade e agenda da #23. Retorna None
    tanto para acesso negado quanto para ID inexistente. A rota não recebe
    turma, matéria ou caminho de armazenamento do navegador.
    """
    rotas = APIRouter(prefix="/api/v1/aluno/arquivos", tags=["materiais"])
    aluno_autenticado = Depends(exigir_aluno)

    @rotas.get("/{arquivo_id}", response_class=FileResponse)
    def obter_arquivo(
        arquivo_id: Annotated[int, Path(gt=0)],
        sessao: Banco,
        aluno: Annotated[Usuario, aluno_autenticado],
        baixar: Annotated[int, Query(ge=0, le=1)] = 0,
    ) -> FileResponse:
        arquivo = consultar_arquivo(sessao, aluno.id, arquivo_id)
        if arquivo is None:
            raise arquivo_nao_encontrado()
        return responder_arquivo(raiz_armazenamento, arquivo, baixar=baixar == 1)

    return rotas
