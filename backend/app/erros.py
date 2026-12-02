"""Formato padrão de erro da API: {"codigo": "...", "mensagem": "..."}.

`codigo` é estável e serve para o front decidir o que fazer;
`mensagem` é o texto em português para mostrar ao usuário.

Como usar num serviço ou rota (nunca monte o JSON de erro na mão):

    raise nao_encontrado("Matéria não encontrada.")
    raise conflito("Este professor já é responsável por outra matéria.",
                   codigo="professor_ja_tem_materia")

Toda resposta de erro da API, venha de onde vier (regra de negócio, validação,
rota inexistente, falha inesperada), sai neste formato.
"""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.mensagens_validacao import traduzir_erro

logger = logging.getLogger(__name__)

CODIGOS_POR_STATUS = {
    400: "requisicao_invalida",
    401: "nao_autenticado",
    403: "acesso_negado",
    404: "nao_encontrado",
    405: "metodo_nao_permitido",
    409: "conflito",
    422: "dados_invalidos",
    500: "erro_interno",
    503: "servico_indisponivel",
}


# Mensagens em português para os erros que o próprio framework gera (rota
# inexistente, método errado...), que vêm em inglês.
MENSAGENS_PADRAO = {
    400: "Requisição inválida.",
    401: "Sua sessão expirou. Entre novamente.",
    403: "Você não tem permissão para esta ação.",
    404: "Recurso não encontrado.",
    405: "Método não permitido para este endereço.",
    409: "A ação conflita com o estado atual dos dados.",
    422: "Dados inválidos.",
    500: "Ocorreu um erro inesperado. Tente novamente.",
    503: "Serviço temporariamente indisponível.",
}


def _mensagem_http(status: int, detalhe: object) -> str:
    """Troca a frase padrão em inglês ("Not Found") pela versão em português."""
    texto = str(detalhe)
    try:
        padrao_ingles = HTTPStatus(status).phrase
    except ValueError:
        padrao_ingles = ""
    if texto == padrao_ingles and status in MENSAGENS_PADRAO:
        return MENSAGENS_PADRAO[status]
    return texto


class ErroResposta(BaseModel):
    """Corpo de toda resposta de erro (usado também na documentação /docs)."""

    codigo: str = Field(examples=["nao_encontrado"])
    mensagem: str = Field(examples=["Recurso não encontrado."])


class ErroAPI(Exception):
    """Erro de regra de negócio, lançado pelos serviços."""

    def __init__(self, status: int, codigo: str, mensagem: str) -> None:
        super().__init__(mensagem)
        self.status = status
        self.codigo = codigo
        self.mensagem = mensagem


def _erro(status: int, mensagem: str, codigo: str | None) -> ErroAPI:
    return ErroAPI(status, codigo or CODIGOS_POR_STATUS[status], mensagem)


def requisicao_invalida(mensagem: str, codigo: str | None = None) -> ErroAPI:
    """400: o pedido está malformado ou é incoerente."""
    return _erro(400, mensagem, codigo)


def nao_autenticado(
    mensagem: str = "Sua sessão expirou. Entre novamente.", codigo: str | None = None
) -> ErroAPI:
    """401: não há login válido."""
    return _erro(401, mensagem, codigo)


def acesso_negado(
    mensagem: str = "Você não tem permissão para esta ação.", codigo: str | None = None
) -> ErroAPI:
    """403: há login, mas o perfil não pode fazer isto."""
    return _erro(403, mensagem, codigo)


def nao_encontrado(mensagem: str = "Recurso não encontrado.", codigo: str | None = None) -> ErroAPI:
    """404: o recurso não existe (ou não pode ser revelado a este usuário)."""
    return _erro(404, mensagem, codigo)


def conflito(mensagem: str, codigo: str | None = None) -> ErroAPI:
    """409: a ação bate com o estado atual (ex.: e-mail já cadastrado)."""
    return _erro(409, mensagem, codigo)


def dados_invalidos(mensagem: str, codigo: str | None = None) -> ErroAPI:
    """422: dados bem formados, mas que violam uma regra de negócio."""
    return _erro(422, mensagem, codigo)


def servico_indisponivel(mensagem: str, codigo: str | None = None) -> ErroAPI:
    """503: uma dependência (ex.: o banco) está fora do ar."""
    return _erro(503, mensagem, codigo)


def _resposta(status: int, codigo: str, mensagem: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"codigo": codigo, "mensagem": mensagem})


def registrar_tratadores_de_erro(app: FastAPI) -> None:
    @app.exception_handler(ErroAPI)
    async def _erro_api(_: Request, erro: ErroAPI) -> JSONResponse:
        return _resposta(erro.status, erro.codigo, erro.mensagem)

    @app.exception_handler(RequestValidationError)
    async def _erro_validacao(_: Request, erro: RequestValidationError) -> JSONResponse:
        # Mostra o primeiro problema encontrado, em português.
        return _resposta(422, "dados_invalidos", traduzir_erro(erro.errors()[0]))

    @app.exception_handler(StarletteHTTPException)
    async def _erro_http(_: Request, erro: StarletteHTTPException) -> JSONResponse:
        codigo = CODIGOS_POR_STATUS.get(erro.status_code, "erro")
        return _resposta(erro.status_code, codigo, _mensagem_http(erro.status_code, erro.detail))

    @app.exception_handler(Exception)
    async def _erro_inesperado(_: Request, erro: Exception) -> JSONResponse:
        # Detalhes técnicos vão para o log, nunca para o usuário.
        logger.error("Erro inesperado na requisição", exc_info=erro)
        return _resposta(500, "erro_interno", MENSAGENS_PADRAO[500])
