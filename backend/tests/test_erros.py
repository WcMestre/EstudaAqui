"""Formato padrão de erro: {"codigo": "...", "mensagem": "..."} com o status certo."""

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app import erros
from app.erros import registrar_tratadores_de_erro


class _Corpo(BaseModel):
    nome: str


@pytest.fixture
def cliente_de_erros():
    """Mini-aplicação com uma rota para cada tipo de erro, usando os mesmos tratadores da API."""
    app = FastAPI()
    registrar_tratadores_de_erro(app)

    @app.get("/erro/400")
    def _400():
        raise erros.requisicao_invalida("Pedido malformado.")

    @app.get("/erro/401")
    def _401():
        raise erros.nao_autenticado()

    @app.get("/erro/403")
    def _403():
        raise erros.acesso_negado()

    @app.get("/erro/404")
    def _404():
        raise erros.nao_encontrado("Matéria não encontrada.")

    @app.get("/erro/409")
    def _409():
        raise erros.conflito("Professor já tem matéria.", codigo="professor_ja_tem_materia")

    @app.get("/erro/422")
    def _422():
        raise erros.dados_invalidos("Prazo anterior ao início.")

    @app.get("/erro/503")
    def _503():
        raise erros.servico_indisponivel("Fora do ar.")

    @app.get("/erro/http-403")
    def _http_403():
        raise HTTPException(status_code=403, detail="Só administradores.")

    @app.get("/erro/inesperado")
    def _inesperado():
        raise RuntimeError("segredo interno: senha=123")

    @app.post("/corpo")
    def _corpo(corpo: _Corpo):
        return corpo

    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente


@pytest.mark.parametrize(
    ("rota", "status", "codigo"),
    [
        ("400", 400, "requisicao_invalida"),
        ("401", 401, "nao_autenticado"),
        ("403", 403, "acesso_negado"),
        ("404", 404, "nao_encontrado"),
        ("409", 409, "professor_ja_tem_materia"),
        ("422", 422, "dados_invalidos"),
        ("503", 503, "servico_indisponivel"),
    ],
)
def test_erro_de_negocio_sai_no_formato_padrao(cliente_de_erros, rota, status, codigo):
    resposta = cliente_de_erros.get(f"/erro/{rota}")

    assert resposta.status_code == status
    corpo = resposta.json()
    assert set(corpo) == {"codigo", "mensagem"}
    assert corpo["codigo"] == codigo
    assert corpo["mensagem"]


def test_mensagem_de_negocio_e_preservada(cliente_de_erros):
    assert cliente_de_erros.get("/erro/404").json()["mensagem"] == "Matéria não encontrada."


def test_http_exception_do_fastapi_tambem_usa_o_formato_padrao(cliente_de_erros):
    resposta = cliente_de_erros.get("/erro/http-403")

    assert resposta.status_code == 403
    assert resposta.json() == {"codigo": "acesso_negado", "mensagem": "Só administradores."}


def test_rota_inexistente_responde_404_em_portugues(cliente_de_erros):
    resposta = cliente_de_erros.get("/nao-existe")

    assert resposta.status_code == 404
    assert resposta.json() == {"codigo": "nao_encontrado", "mensagem": "Recurso não encontrado."}


def test_metodo_errado_responde_405_em_portugues(cliente_de_erros):
    resposta = cliente_de_erros.post("/erro/404")

    assert resposta.status_code == 405
    assert resposta.json()["codigo"] == "metodo_nao_permitido"
    assert "Method" not in resposta.json()["mensagem"]


def test_validacao_de_corpo_responde_422_no_formato_padrao(cliente_de_erros):
    resposta = cliente_de_erros.post("/corpo", json={})

    assert resposta.status_code == 422
    assert resposta.json() == {
        "codigo": "dados_invalidos",
        "mensagem": "O campo 'nome' é obrigatório.",
    }


def test_erro_inesperado_responde_500_sem_vazar_detalhes(cliente_de_erros):
    resposta = cliente_de_erros.get("/erro/inesperado")

    assert resposta.status_code == 500
    assert resposta.json()["codigo"] == "erro_interno"
    assert "segredo" not in resposta.text
    assert "RuntimeError" not in resposta.text


def test_api_real_usa_o_formato_padrao_em_404_401_e_422(cliente):
    assert cliente.get("/api/v1/nao-existe").json()["codigo"] == "nao_encontrado"
    assert cliente.get("/api/v1/auth/eu").status_code == 401
    assert cliente.get("/api/v1/auth/eu").json()["codigo"] == "nao_autenticado"
    resposta = cliente.post("/api/v1/auth/login", json={})
    assert resposta.status_code == 422
    assert set(resposta.json()) == {"codigo", "mensagem"}
