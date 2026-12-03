from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import PositiveInt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.materias import servico
from app.modulos.materias.modelos import Materia
from app.modulos.materias.schemas import (
    MateriaEntrada,
    MateriaSaida,
    ProfessorResumo,
    SituacaoMateria,
)
from app.modulos.usuarios.modelos import Papel
from app.modulos.usuarios.permissoes import para_papel

Banco = Annotated[Session, Depends(obter_sessao)]
roteador = APIRouter(
    prefix="/api/v1/admin/materias",
    tags=["matérias"],
    dependencies=[Depends(para_papel(Papel.ADMIN))],
)


@roteador.get("", response_model=list[MateriaSaida])
def listar(sessao: Banco):
    return list(sessao.scalars(select(Materia).order_by(Materia.nome, Materia.id)))


@roteador.get("/professores-disponiveis", response_model=list[ProfessorResumo])
def listar_professores(sessao: Banco, materia_id: PositiveInt | None = None):
    return servico.professores_disponiveis(sessao, materia_id)


@roteador.get("/{materia_id}", response_model=MateriaSaida)
def consultar(materia_id: PositiveInt, sessao: Banco):
    return servico.obter(sessao, materia_id)


@roteador.post("", status_code=201, response_model=MateriaSaida)
def criar(entrada: MateriaEntrada, sessao: Banco):
    return servico.salvar(sessao, entrada)


@roteador.put("/{materia_id}", response_model=MateriaSaida)
def editar(materia_id: PositiveInt, entrada: MateriaEntrada, sessao: Banco):
    return servico.salvar(sessao, entrada, materia_id)


@roteador.patch("/{materia_id}/ativo", response_model=MateriaSaida)
def alterar_situacao(materia_id: PositiveInt, entrada: SituacaoMateria, sessao: Banco):
    materia = servico.obter(sessao, materia_id, bloquear=True)
    if entrada.ativo:
        servico.professor_ativo(sessao, materia.professor_id)
    materia.ativo = entrada.ativo
    sessao.commit()
    return materia
