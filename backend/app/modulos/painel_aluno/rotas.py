from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import PositiveInt
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.painel_aluno.consultas import consultar_conteudo
from app.modulos.painel_aluno.fontes import FontesConteudo, obter_fontes
from app.modulos.painel_aluno.schemas import ConteudoMateria
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.permissoes import para_papel

Aluno = Annotated[Usuario, Depends(para_papel(Papel.ALUNO))]
Banco = Annotated[Session, Depends(obter_sessao)]
Fontes = Annotated[FontesConteudo, Depends(obter_fontes)]
roteador = APIRouter(prefix="/api/v1/aluno", tags=["conteúdo do aluno"])


@roteador.get("/materias/{materia_id}/conteudo", response_model=ConteudoMateria)
def painel_materia(materia_id: PositiveInt, aluno: Aluno, sessao: Banco, fontes: Fontes):
    return consultar_conteudo(sessao, fontes, aluno.id, materia_id)
