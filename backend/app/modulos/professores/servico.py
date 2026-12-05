from datetime import UTC, datetime

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.professores.estado import INDICE_EMAIL, estado_conta, ler_estado_conta
from app.modulos.professores.schemas import DadosProfessor, NovoProfessor, TrocaSenhaInicial
from app.modulos.recuperacao_senha.modelos import TokenRedefinicaoSenha
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.seguranca import gerar_hash_senha, verificar_senha


def listar_professores(
    sessao: Session, pagina: int, tamanho: int, ativo: bool | None
) -> tuple[list[Usuario], int]:
    consulta = select(Usuario).where(Usuario.papel == Papel.PROFESSOR)
    if ativo is not None:
        consulta = consulta.where(Usuario.ativo == ativo)
    total = sessao.scalar(select(func.count()).select_from(consulta.subquery())) or 0
    professores = sessao.scalars(
        consulta.order_by(Usuario.nome, Usuario.id).offset((pagina - 1) * tamanho).limit(tamanho)
    )
    return list(professores), total


def obter_professor(sessao: Session, professor_id: int, *, travar: bool = False) -> Usuario:
    consulta = select(Usuario).where(Usuario.id == professor_id, Usuario.papel == Papel.PROFESSOR)
    if travar:
        consulta = consulta.with_for_update().execution_options(populate_existing=True)
    professor = sessao.scalar(consulta)
    if professor is None:
        raise ErroAPI(404, "professor_nao_encontrado", "Professor não encontrado.")
    return professor


def _salvar(sessao: Session) -> None:
    try:
        sessao.commit()
    except IntegrityError as erro:
        sessao.rollback()
        _traduzir_conflito(erro)
        raise


def _traduzir_conflito(erro: IntegrityError) -> None:
    restricao = getattr(getattr(erro.orig, "diag", None), "constraint_name", None)
    if restricao in {INDICE_EMAIL, "usuarios_email_key"}:
        raise ErroAPI(409, "email_duplicado", "Este e-mail já está cadastrado.") from erro


def cadastrar_professor(sessao: Session, dados: NovoProfessor) -> Usuario:
    professor = Usuario(
        nome=dados.nome,
        email=dados.email.lower(),
        papel=Papel.PROFESSOR,
        ativo=True,
        senha_hash=gerar_hash_senha(dados.senha_provisoria),
    )
    sessao.add(professor)
    try:
        sessao.flush()
        sessao.execute(
            update(estado_conta)
            .where(estado_conta.c.id == professor.id)
            .values(troca_senha_obrigatoria=True)
        )
    except IntegrityError as erro:
        sessao.rollback()
        _traduzir_conflito(erro)
        raise
    _salvar(sessao)
    return professor


def editar_professor(sessao: Session, professor_id: int, dados: DadosProfessor) -> Usuario:
    professor = obter_professor(sessao, professor_id, travar=True)
    professor.nome = dados.nome
    professor.email = dados.email.lower()
    _salvar(sessao)
    return professor


def alterar_situacao(sessao: Session, professor_id: int, ativo: bool) -> Usuario:
    professor = obter_professor(sessao, professor_id, travar=True)
    if professor.ativo != ativo:
        professor.ativo = ativo
        if not ativo:
            # A geração da sessão muda na mesma transação da inativação.
            # Reativar não restaura cookies emitidos para a geração anterior.
            sessao.execute(
                update(estado_conta)
                .where(estado_conta.c.id == professor.id)
                .values(versao_sessao=estado_conta.c.versao_sessao + 1)
            )
    _salvar(sessao)
    return professor


def trocar_senha_inicial(sessao: Session, professor_id: int, dados: TrocaSenhaInicial) -> None:
    """Usar com o ID da sessão autenticada, após a checagem de CSRF."""
    professor = obter_professor(sessao, professor_id, travar=True)
    estado = ler_estado_conta(sessao, professor.id)
    if not professor.ativo or estado is None or not estado.troca_senha_obrigatoria:
        raise ErroAPI(403, "troca_indisponivel", "A troca de senha inicial está indisponível.")
    if not verificar_senha(dados.senha_atual, professor.senha_hash):
        raise ErroAPI(400, "senha_atual_invalida", "A senha atual está incorreta.")
    if dados.senha_atual == dados.nova_senha:
        raise ErroAPI(422, "senha_repetida", "Escolha uma senha diferente da provisória.")

    professor.senha_hash = gerar_hash_senha(dados.nova_senha)
    professor.senha_alterada_em = datetime.now(UTC)
    # A recuperação também trava primeiro o usuário e só depois seus links.
    # Manter a ordem evita deadlock entre redefinição e troca inicial.
    sessao.execute(
        update(estado_conta)
        .where(estado_conta.c.id == professor.id)
        .values(troca_senha_obrigatoria=False, versao_sessao=estado_conta.c.versao_sessao + 1)
    )
    sessao.execute(
        update(TokenRedefinicaoSenha)
        .where(
            TokenRedefinicaoSenha.usuario_id == professor.id,
            TokenRedefinicaoSenha.usado_em.is_(None),
            TokenRedefinicaoSenha.ativo.is_(True),
        )
        .values(ativo=False)
    )
    _salvar(sessao)
