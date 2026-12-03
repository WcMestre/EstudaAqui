from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modulos.materias.modelos import Materia
from app.modulos.materias.schemas import ProfessorResumo
from app.modulos.painel_professor.dependencias import ContextoProfessor, professor_sem_materia
from app.modulos.painel_professor.schemas import ConteudoDoPainel, PainelMateria, TurmaDoPainel


def turmas_da_materia(sessao: Session, materia_id: int) -> list[TurmaDoPainel]:
    """Turmas que cursam a matéria, com o total de alunos de cada uma.

    # Integra com #10/#11: turmas e matrículas ainda não existem. Ao integrar,
    # trocar só esta função por UMA consulta agregada (JOIN turma_materias,
    # LEFT JOIN matrículas ativas, COUNT ... GROUP BY turma), sem N+1.
    """
    return []


def conteudos_da_materia(sessao: Session, materia_id: int) -> list[ConteudoDoPainel]:
    """Conteúdos publicados na matéria.

    # Integra com #16/#37: ler da tabela de publicações filtrando por materia_id.
    """
    return []


def montar_painel(sessao: Session, contexto: ContextoProfessor) -> PainelMateria:
    # O id vem da sessão, nunca do cliente. Refiltrar pelo professor cobre a troca
    # de responsável entre a dependência e esta leitura. O responsável vem no JOIN.
    materia = sessao.scalars(
        select(Materia).where(
            Materia.id == contexto.materia_id, Materia.professor_id == contexto.professor_id
        )
    ).one_or_none()
    if materia is None:
        raise professor_sem_materia()
    return PainelMateria(
        id=materia.id,
        nome=materia.nome,
        descricao=materia.descricao,
        ativo=materia.ativo,
        professor=ProfessorResumo.model_validate(materia.professor),
        turmas=turmas_da_materia(sessao, materia.id),
        conteudos=conteudos_da_materia(sessao, materia.id),
    )
