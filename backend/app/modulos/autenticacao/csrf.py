from fastapi import Request

from app.config import configuracoes
from app.erros import ErroAPI


def verificar_origem(request: Request) -> None:
    """Protege mutações autenticadas por cookie, inclusive se Origin faltar."""
    if request.headers.get("origin") != configuracoes.frontend_url:
        raise ErroAPI(403, "origem_nao_permitida", "Origem da requisição não permitida.")
