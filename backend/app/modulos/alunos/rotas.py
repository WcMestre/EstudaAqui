"""Cadastro de alunos pelo administrador (issue [1.7])."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import PositiveInt
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.modulos.alunos import servico
from app.modulos.alunos.schemas import AlunoEdicao, AlunoEntrada, AlunoSaida, SituacaoAluno
from app.modulos.usuarios.modelos import Papel
from app.modulos.usuarios.permissoes import para_papel

Banco = Annotated[Session, Depends(obter_sessao)]
roteador = APIRouter(
    prefix="/api/v1/admin/alunos",
    tags=["alunos"],
    dependencies=[Depends(para_papel(Papel.ADMIN))],
)


@roteador.get("", response_model=list[AlunoSaida])
def listar(sessao: Banco):
    return servico.listar(sessao)


@roteador.post("", status_code=201, response_model=AlunoSaida)
def criar(entrada: AlunoEntrada, sessao: Banco):
    return servico.criar(sessao, entrada)


@roteador.get("/{aluno_id}", response_model=AlunoSaida)
def consultar(aluno_id: PositiveInt, sessao: Banco):
    return servico.obter(sessao, aluno_id)


@roteador.put("/{aluno_id}", response_model=AlunoSaida)
def editar(aluno_id: PositiveInt, entrada: AlunoEdicao, sessao: Banco):
    return servico.editar(sessao, aluno_id, entrada)


@roteador.patch("/{aluno_id}/ativo", response_model=AlunoSaida)
def alterar_situacao(aluno_id: PositiveInt, entrada: SituacaoAluno, sessao: Banco):
    return servico.alterar_situacao(sessao, aluno_id, entrada.ativo)
