"""Regras do cadastro de alunos (issue [1.7]).

Aluno é um `Usuario` com `papel = 'aluno'` e `matricula`. O vínculo com turmas
(tabela `matriculas`) entra quando a issue [1.6] estiver integrada.
"""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.alunos.schemas import AlunoEdicao, AlunoEntrada, DadosDoAluno
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.seguranca import gerar_hash_senha

RESTRICAO_EMAIL = "usuarios_email_key"
RESTRICAO_MATRICULA = "usuarios_matricula_key"


def _email_em_uso() -> ErroAPI:
    return ErroAPI(409, "email_duplicado", "Já existe um usuário com este e-mail.")


def _matricula_em_uso() -> ErroAPI:
    return ErroAPI(409, "matricula_duplicada", "Já existe um aluno com esta matrícula.")


def listar(sessao: Session) -> list[Usuario]:
    consulta = select(Usuario).where(Usuario.papel == Papel.ALUNO)
    return list(sessao.scalars(consulta.order_by(Usuario.nome, Usuario.id)))


def obter(sessao: Session, aluno_id: int, *, bloquear: bool = False) -> Usuario:
    """Só devolve usuários com perfil de aluno; qualquer outro id é 'não encontrado'."""
    consulta = select(Usuario).where(Usuario.id == aluno_id, Usuario.papel == Papel.ALUNO)
    if bloquear:
        consulta = consulta.with_for_update()
    aluno = sessao.scalar(consulta)
    if aluno is None:
        raise ErroAPI(404, "aluno_nao_encontrado", "Aluno não encontrado.")
    return aluno


def _verificar_duplicidade(
    sessao: Session, dados: DadosDoAluno, ignorar_id: int | None = None
) -> None:
    """Mensagem clara antes de tentar gravar (o banco continua sendo a barreira final)."""
    mesmo_email = select(Usuario.id).where(func.lower(Usuario.email) == dados.email.lower())
    mesma_matricula = select(Usuario.id).where(Usuario.matricula == dados.matricula)
    if ignorar_id is not None:
        mesmo_email = mesmo_email.where(Usuario.id != ignorar_id)
        mesma_matricula = mesma_matricula.where(Usuario.id != ignorar_id)
    if sessao.scalar(mesmo_email) is not None:
        raise _email_em_uso()
    if sessao.scalar(mesma_matricula) is not None:
        raise _matricula_em_uso()


def _gravar(sessao: Session) -> None:
    try:
        sessao.commit()
    except IntegrityError as erro:
        # Outro pedido gravou o mesmo e-mail/matrícula entre a checagem e o commit.
        sessao.rollback()
        restricao = getattr(getattr(erro.orig, "diag", None), "constraint_name", None)
        if restricao == RESTRICAO_EMAIL:
            raise _email_em_uso() from erro
        if restricao == RESTRICAO_MATRICULA:
            raise _matricula_em_uso() from erro
        raise


def criar(sessao: Session, entrada: AlunoEntrada) -> Usuario:
    _verificar_duplicidade(sessao, entrada)
    aluno = Usuario(
        nome=entrada.nome,
        email=entrada.email,
        matricula=entrada.matricula,
        senha_hash=gerar_hash_senha(entrada.senha_provisoria),
        papel=Papel.ALUNO,
    )
    sessao.add(aluno)
    _gravar(sessao)
    return aluno


def editar(sessao: Session, aluno_id: int, entrada: AlunoEdicao) -> Usuario:
    aluno = obter(sessao, aluno_id, bloquear=True)
    _verificar_duplicidade(sessao, entrada, ignorar_id=aluno.id)
    aluno.nome = entrada.nome
    aluno.email = entrada.email
    aluno.matricula = entrada.matricula
    _gravar(sessao)
    return aluno


def alterar_situacao(sessao: Session, aluno_id: int, ativo: bool) -> Usuario:
    """Inativar não apaga nada: o cadastro e o histórico permanecem; só o acesso é barrado."""
    aluno = obter(sessao, aluno_id, bloquear=True)
    aluno.ativo = ativo
    sessao.commit()
    return aluno
