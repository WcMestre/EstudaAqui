from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.materias.modelos import RESPONSAVEL_UNICO, Materia
from app.modulos.materias.schemas import MateriaEntrada
from app.modulos.usuarios.modelos import Papel, Usuario


def obter(sessao: Session, materia_id: int, *, bloquear: bool = False) -> Materia:
    consulta = select(Materia).where(Materia.id == materia_id)
    if bloquear:
        consulta = consulta.with_for_update(of=Materia)
    materia = sessao.scalar(consulta)
    if materia is None:
        raise ErroAPI(404, "materia_nao_encontrada", "Matéria não encontrada.")
    return materia


def professores_disponiveis(sessao: Session, materia_id: int | None) -> list[Usuario]:
    ocupadas = select(Materia.id).where(Materia.professor_id == Usuario.id)
    if materia_id is not None:
        obter(sessao, materia_id)
        ocupadas = ocupadas.where(Materia.id != materia_id)
    consulta = (
        select(Usuario)
        .where(Usuario.papel == Papel.PROFESSOR, Usuario.ativo.is_(True), ~ocupadas.exists())
        .order_by(Usuario.nome, Usuario.id)
    )
    return list(sessao.scalars(consulta))


def _conflito() -> ErroAPI:
    return ErroAPI(409, "professor_ocupado", "Este professor já é responsável por outra matéria.")


def professor_ativo(sessao: Session, professor_id: int) -> Usuario:
    professor = sessao.scalar(
        select(Usuario)
        .where(Usuario.id == professor_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if professor is None or professor.papel != Papel.PROFESSOR or not professor.ativo:
        raise ErroAPI(422, "professor_invalido", "Selecione um professor ativo.")
    return professor


def salvar(sessao: Session, entrada: MateriaEntrada, materia_id: int | None = None) -> Materia:
    materia = Materia() if materia_id is None else obter(sessao, materia_id, bloquear=True)
    professor = professor_ativo(sessao, entrada.professor_id)

    ocupadas = select(Materia.id).where(Materia.professor_id == professor.id)
    if materia_id is not None:
        ocupadas = ocupadas.where(Materia.id != materia_id)
    if sessao.scalar(ocupadas) is not None:
        raise _conflito()

    materia.nome = entrada.nome
    materia.descricao = entrada.descricao
    materia.professor = professor
    sessao.add(materia)
    try:
        sessao.commit()
    except IntegrityError as erro:
        sessao.rollback()
        if getattr(getattr(erro.orig, "diag", None), "constraint_name", None) == RESPONSAVEL_UNICO:
            raise _conflito() from erro
        raise
    return materia
