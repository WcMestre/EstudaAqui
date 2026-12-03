"""Dependências de todas as rotas `/api/v1/professor/*` (issue [2.1]).

A matéria do professor é SEMPRE derivada do usuário da sessão. Nenhuma rota
deste prefixo recebe id de matéria ou de professor vindo do cliente: assim não
há como pedir a matéria de outro professor (IDOR), nem por URL nem pela API.
"""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.erros import ErroAPI
from app.modulos.materias.modelos import Materia
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.permissoes import para_papel

# Hoje a conferência de papel usa o para_papel do cadastro de matérias (#9).
# A troca pela dependência central de perfil (exigir_papel) fica para a #7.
somente_professor = para_papel(Papel.PROFESSOR)


@dataclass(frozen=True)
class ContextoProfessor:
    """Matéria e identidade do professor logado.

    Mesmos campos do ContextoPublicacao esperado pela #37 (publicações), para
    que `materia_do_professor` possa ser passada a `criar_rotas_publicacoes`.
    """

    materia_id: int
    professor_id: int
    materia_ativa: bool


def professor_sem_materia() -> ErroAPI:
    """Mesma resposta para "não tem matéria" e "a matéria não é mais sua"."""
    return ErroAPI(
        404,
        "professor_sem_materia",
        "Você ainda não é responsável por nenhuma matéria. Procure o administrador.",
    )


def materia_do_professor(
    professor: Annotated[Usuario, Depends(somente_professor)],
    sessao: Annotated[Session, Depends(obter_sessao)],
) -> ContextoProfessor:
    """Professor ativo e logado (401/403) com matéria vinculada (404).

    A restrição única de `materias.professor_id` garante no máximo uma linha.
    Lê só as colunas necessárias: a dependência roda em toda rota do prefixo.
    """
    materia = sessao.execute(
        select(Materia.id, Materia.ativo).where(Materia.professor_id == professor.id)
    ).one_or_none()
    if materia is None:
        raise professor_sem_materia()
    return ContextoProfessor(
        materia_id=materia.id, professor_id=professor.id, materia_ativa=materia.ativo
    )


MateriaDoProfessor = Annotated[ContextoProfessor, Depends(materia_do_professor)]


def exigir_materia_ativa(contexto: MateriaDoProfessor) -> ContextoProfessor:
    """Para rotas de escrita: matéria inativa bloqueia novas publicações."""
    if not contexto.materia_ativa:
        raise ErroAPI(
            409,
            "materia_inativa",
            "Esta matéria está inativa e não aceita novas publicações. Procure o administrador.",
        )
    return contexto
