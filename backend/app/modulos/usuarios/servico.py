"""Regras de usuários reutilizadas por outros módulos e pelo seed.

O CRUD de professores e alunos entra nas issues 1.4 e 1.7, neste módulo.
"""

from email_validator import EmailNotValidError, validate_email
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.erros import conflito, dados_invalidos
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.seguranca import gerar_hash_senha

TAMANHO_MINIMO_SENHA = 8
TAMANHO_MAXIMO_SENHA = 128


def normalizar_email(email: str) -> str:
    """Valida o e-mail e o devolve na forma padronizada (a mesma usada no login)."""
    try:
        return validate_email(email.strip(), check_deliverability=False).normalized
    except EmailNotValidError:
        raise dados_invalidos("Informe um e-mail válido.") from None


def validar_tamanho_da_senha(senha: str) -> None:
    if not TAMANHO_MINIMO_SENHA <= len(senha) <= TAMANHO_MAXIMO_SENHA:
        raise dados_invalidos(
            f"A senha deve ter entre {TAMANHO_MINIMO_SENHA} e {TAMANHO_MAXIMO_SENHA} caracteres."
        )


def buscar_por_email(sessao: Session, email: str) -> Usuario | None:
    """Busca sem diferenciar maiúsculas de minúsculas, para não duplicar cadastros."""
    return sessao.scalar(select(Usuario).where(func.lower(Usuario.email) == email.lower()))


def garantir_administrador(
    sessao: Session, *, nome: str, email: str, senha: str
) -> tuple[Usuario, bool]:
    """Cria o administrador se ele ainda não existe. Pode ser chamada quantas vezes quiser.

    Devolve (usuário, criado). Se o e-mail já existe como administrador, nada é
    alterado (nem a senha) e `criado` é False. Se o e-mail pertence a outro perfil,
    levanta conflito: o seed nunca promove um usuário comum a administrador.
    """
    email = normalizar_email(email)
    nome = nome.strip()
    if not nome:
        raise dados_invalidos("Informe o nome do administrador.")

    existente = buscar_por_email(sessao, email)
    if existente is None:
        validar_tamanho_da_senha(senha)
        admin = Usuario(
            nome=nome, email=email, senha_hash=gerar_hash_senha(senha), papel=Papel.ADMIN
        )
        sessao.add(admin)
        try:
            sessao.commit()
        except IntegrityError:
            # Outro processo criou o mesmo e-mail entre a busca e a gravação.
            sessao.rollback()
            existente = buscar_por_email(sessao, email)
            if existente is None:
                raise
        else:
            return admin, True

    if existente.papel != Papel.ADMIN:
        raise conflito(
            f"O e-mail {email} já pertence a um usuário com o perfil '{existente.papel}'.",
            codigo="email_de_outro_perfil",
        )
    return existente, False
