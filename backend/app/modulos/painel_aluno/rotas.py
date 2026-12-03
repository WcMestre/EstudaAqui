from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import PositiveInt
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.painel_aluno.busca import buscar
from app.modulos.painel_aluno.consultas import consultar_conteudo
from app.modulos.painel_aluno.fontes import FontesConteudo, obter_fontes
from app.modulos.painel_aluno.schemas import ConteudoMateria, PaginaBusca
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.permissoes import para_papel

Aluno = Annotated[Usuario, Depends(para_papel(Papel.ALUNO))]
Banco = Annotated[Session, Depends(obter_sessao)]
Fontes = Annotated[FontesConteudo, Depends(obter_fontes)]
roteador = APIRouter(prefix="/api/v1/aluno", tags=["conteúdo do aluno"])


@roteador.get("/materias/{materia_id}/conteudo", response_model=ConteudoMateria)
def painel_materia(materia_id: PositiveInt, aluno: Aluno, sessao: Banco, fontes: Fontes):
    return consultar_conteudo(sessao, fontes, aluno.id, materia_id)


@roteador.get("/busca", response_model=PaginaBusca)
def buscar_conteudo(
    aluno: Aluno,
    sessao: Banco,
    fontes: Fontes,
    q: Annotated[str, Query(min_length=2, max_length=100)],
    materia_id: PositiveInt | None = None,
    pagina: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    tamanho: Annotated[int, Query(ge=1, le=50)] = 20,
):
    return buscar(sessao, fontes, aluno.id, q, materia_id, pagina, tamanho)
