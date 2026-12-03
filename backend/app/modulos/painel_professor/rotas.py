from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.painel_professor import servico
from app.modulos.painel_professor.dependencias import MateriaDoProfessor, materia_do_professor
from app.modulos.painel_professor.schemas import PainelMateria

# A dependência no roteador vale para toda rota nova deste prefixo.
roteador = APIRouter(
    prefix="/api/v1/professor",
    tags=["painel do professor"],
    dependencies=[Depends(materia_do_professor)],
)


@roteador.get("/materia", response_model=PainelMateria)
def minha_materia(
    contexto: MateriaDoProfessor, sessao: Annotated[Session, Depends(obter_sessao)]
) -> PainelMateria:
    return servico.montar_painel(sessao, contexto)
