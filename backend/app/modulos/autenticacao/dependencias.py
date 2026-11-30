"""Dependências que protegem rotas (issue [1.1]).

Uso numa rota:
    usuario: Usuario = Depends(usuario_atual)               # exige estar logado
    usuario: Usuario = Depends(exigir_papel("admin"))       # exige um papel
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Cookie, Depends
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.config import configuracoes
from app.erros import ErroAPI
from app.modulos.autenticacao.sessao import ler_token
from app.modulos.usuarios.modelos import Usuario


def nao_autenticado() -> ErroAPI:
    """Sem cookie de sessão: a pessoa simplesmente ainda não entrou."""
    return ErroAPI(401, "nao_autenticado", "Faça login para continuar.")


def sessao_expirada() -> ErroAPI:
    """Havia cookie, mas ele não vale mais (venceu, foi adulterado, a conta foi
    inativada ou a senha foi trocada). O front mostra o aviso de sessão expirada."""
    return ErroAPI(401, "sessao_expirada", "Sua sessão expirou. Entre novamente.")


def usuario_atual(
    sessao: Annotated[Session, Depends(obter_sessao)],
    token: Annotated[str | None, Cookie(alias=configuracoes.cookie_sessao_nome)] = None,
) -> Usuario:
    if not token:
        raise nao_autenticado()

    conteudo = ler_token(token)
    if conteudo is None:
        raise sessao_expirada()

    # A conta é conferida a CADA requisição: quem é inativado perde o acesso na
    # hora, sem esperar o token vencer.
    usuario = sessao.get(Usuario, int(conteudo["sub"]))
    if usuario is None or not usuario.ativo:
        raise sessao_expirada()

    # Issue [1.2] (NÃO remover): sessão aberta antes da última troca de senha
    # não vale mais.
    if usuario.senha_alterada_em and conteudo["iat"] < usuario.senha_alterada_em.timestamp():
        raise sessao_expirada()
    return usuario


def exigir_papel(*papeis: str) -> Callable[[Usuario], Usuario]:
    """Fábrica de dependência: só deixa passar quem tem um dos papéis (senão 403).

    A regra de permissão fica sempre no back-end; esconder botão no front não basta.
    """

    def _verificar(usuario: Annotated[Usuario, Depends(usuario_atual)]) -> Usuario:
        if usuario.papel not in papeis:
            raise ErroAPI(403, "acesso_negado", "Você não tem permissão para acessar isto.")
        return usuario

    return _verificar
