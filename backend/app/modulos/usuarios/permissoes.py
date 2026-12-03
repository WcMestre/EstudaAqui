"""Autorização das rotas próprias sobre a sessão existente."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from app.erros import ErroAPI
from app.modulos.autenticacao.dependencias import usuario_atual
from app.modulos.usuarios.modelos import Papel, Usuario


def para_papel(papel: Papel) -> Callable[..., Usuario]:
    def verificar(usuario: Annotated[Usuario, Depends(usuario_atual)]) -> Usuario:
        if usuario.papel != papel:
            raise ErroAPI(403, "acesso_negado", "Você não tem permissão para acessar esta área.")
        return usuario

    return verificar
