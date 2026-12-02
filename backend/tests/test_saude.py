"""GET /api/v1/saude: 200 com o banco conectado e 503 sem ele (issue [0.2])."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

URL = "/api/v1/saude"


def test_saude_responde_200_com_o_banco_conectado(cliente):
    resposta = cliente.get(URL)

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


@pytest.fixture
def cliente_sem_banco():
    """Cliente cuja conexão com o banco falha de verdade (porta sem ninguém ouvindo)."""
    from app.banco import obter_sessao
    from app.main import app

    # Porta 1 recusa a conexão na hora: simula o Postgres fora do ar sem esperar timeout.
    engine_quebrado = create_engine("postgresql+psycopg://x:x@127.0.0.1:1/x")

    def sessao_quebrada():
        with sessionmaker(engine_quebrado)() as sessao:
            yield sessao

    app.dependency_overrides[obter_sessao] = sessao_quebrada
    try:
        with TestClient(app, base_url="https://testserver") as cliente_http:
            yield cliente_http
    finally:
        app.dependency_overrides.pop(obter_sessao, None)
        engine_quebrado.dispose()


def test_saude_responde_503_sem_banco_no_formato_padrao_de_erro(cliente_sem_banco):
    resposta = cliente_sem_banco.get(URL)

    assert resposta.status_code == 503
    assert resposta.json() == {
        "codigo": "banco_indisponivel",
        "mensagem": "Não foi possível conectar ao banco de dados.",
    }


def test_saude_nao_exige_login(cliente):
    assert cliente.get(URL).status_code == 200


def test_documentacao_interativa_em_docs(cliente):
    resposta = cliente.get("/docs")

    assert resposta.status_code == 200
    assert "text/html" in resposta.headers["content-type"]


def test_openapi_documenta_a_rota_de_saude_e_o_formato_de_erro(cliente):
    esquema = cliente.get("/openapi.json").json()

    respostas = esquema["paths"][URL]["get"]["responses"]
    assert "200" in respostas
    assert respostas["503"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErroResposta"
    }
    assert set(esquema["components"]["schemas"]["ErroResposta"]["properties"]) == {
        "codigo",
        "mensagem",
    }
