"""Verificação de saúde da API."""

import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.erros import ErroAPI, servico_indisponivel

logger = logging.getLogger(__name__)


def verificar_banco(sessao: Session) -> None:
    """Faz uma consulta mínima; se o banco não responder, levanta o erro 503."""
    try:
        sessao.execute(text("SELECT 1"))
    except SQLAlchemyError as erro:
        logger.warning("Banco de dados indisponível: %s", erro.__class__.__name__)
        raise _banco_indisponivel() from erro


def _banco_indisponivel() -> ErroAPI:
    return servico_indisponivel(
        "Não foi possível conectar ao banco de dados.", codigo="banco_indisponivel"
    )
