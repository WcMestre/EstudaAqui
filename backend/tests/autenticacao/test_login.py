"""Testes da issue [1.1]: entrar e sair do sistema."""

from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.config import configuracoes
from app.erros import registrar_tratadores_de_erro
from app.modulos.autenticacao.dependencias import exigir_papel
from app.modulos.autenticacao.rotas import roteador as rotas_autenticacao
from app.modulos.usuarios.modelos import Usuario

URL_LOGIN = "/api/v1/auth/login"
URL_LOGOUT = "/api/v1/auth/logout"
URL_EU = "/api/v1/auth/eu"
SENHA = "Senha@12345"


def entrar(cliente, email="aluno@example.com", senha=SENHA):
    return cliente.post(URL_LOGIN, json={"email": email, "senha": senha})


@pytest.fixture
def usuarios(criar_usuario):
    return {
        "admin": criar_usuario("admin@example.com", SENHA, "Ana Admin", "admin"),
        "professor": criar_usuario("professor@example.com", SENHA, "Paulo Prof", "professor"),
        "aluno": criar_usuario("aluno@example.com", SENHA, "Alice Aluna", "aluno"),
        "inativo": criar_usuario("inativo@example.com", SENHA, "Ivo Inativo", "aluno", ativo=False),
    }


def token_com(usuario_id: int, expira_em: timedelta, segredo: str | None = None) -> str:
    agora = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(usuario_id), "iat": agora.timestamp(), "exp": agora + expira_em},
        segredo or configuracoes.jwt_segredo,
        algorithm=configuracoes.jwt_algoritmo,
    )


# ---- Critério: credenciais corretas levam o usuário à sua área ----------------
@pytest.mark.parametrize(
    ("email", "papel"),
    [
        ("admin@example.com", "admin"),
        ("professor@example.com", "professor"),
        ("aluno@example.com", "aluno"),
    ],
)
def test_login_correto_devolve_usuario_e_papel(cliente, usuarios, email, papel):
    resposta = entrar(cliente, email)
    assert resposta.status_code == 200
    assert resposta.json()["papel"] == papel
    assert "senha" not in resposta.text


def test_email_ignora_maiusculas_e_espacos(cliente, usuarios):
    assert entrar(cliente, "  ALUNO@Example.com ").status_code == 200


def test_cookie_de_sessao_e_httponly_secure_e_samesite_lax(cliente, usuarios):
    cookie = entrar(cliente).headers["set-cookie"].lower()
    assert f"{configuracoes.cookie_sessao_nome}=" in cookie
    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=lax" in cookie
    assert f"max-age={configuracoes.jwt_expira_minutos * 60}" in cookie


# ---- Critério: credenciais incorretas, sem revelar qual falhou -----------------
def test_senha_errada_e_email_inexistente_recebem_a_mesma_resposta(cliente, usuarios):
    errada = entrar(cliente, "aluno@example.com", "outra-senha")
    inexistente = entrar(cliente, "naoexiste@example.com")
    assert errada.status_code == inexistente.status_code == 401
    assert errada.json() == inexistente.json()
    assert errada.json()["mensagem"] == "E-mail ou senha incorretos."
    assert "set-cookie" not in errada.headers


# ---- Critério: usuário inativado não entra --------------------------------------
def test_usuario_inativo_nao_entra_e_a_mensagem_e_a_mesma(cliente, usuarios):
    resposta = entrar(cliente, "inativo@example.com")
    assert resposta.status_code == 401
    assert resposta.json() == entrar(cliente, "naoexiste@example.com").json()


def test_usuario_inativado_depois_de_entrar_perde_o_acesso_na_hora(cliente, usuarios, sql):
    assert entrar(cliente).status_code == 200
    assert cliente.get(URL_EU).status_code == 200
    sql("UPDATE usuarios SET ativo = false WHERE email = 'aluno@example.com'")
    resposta = cliente.get(URL_EU)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "sessao_expirada"


# ---- /eu ---------------------------------------------------------------------------
def test_eu_devolve_o_usuario_logado(cliente, usuarios):
    entrar(cliente, "professor@example.com")
    resposta = cliente.get(URL_EU)
    assert resposta.status_code == 200
    assert resposta.json()["email"] == "professor@example.com"


def test_eu_sem_entrar_responde_nao_autenticado(cliente, usuarios):
    resposta = cliente.get(URL_EU)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "nao_autenticado"


# ---- Critério: "Sair" encerra a sessão -----------------------------------------------
def test_sair_apaga_o_cookie_e_bloqueia_as_rotas_protegidas(cliente, usuarios):
    entrar(cliente)
    assert cliente.get(URL_EU).status_code == 200
    assert cliente.post(URL_LOGOUT).status_code == 204
    assert cliente.get(URL_EU).status_code == 401


def test_sair_sem_estar_logado_nao_e_erro(cliente):
    assert cliente.post(URL_LOGOUT).status_code == 204


# ---- Critério: sessão expirada ----------------------------------------------------------
def test_token_vencido_responde_sessao_expirada(cliente, usuarios):
    cliente.cookies.set(
        configuracoes.cookie_sessao_nome, token_com(usuarios["aluno"].id, timedelta(minutes=-1))
    )
    resposta = cliente.get(URL_EU)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "sessao_expirada"


def test_token_com_assinatura_errada_e_recusado(cliente, usuarios):
    cliente.cookies.set(
        configuracoes.cookie_sessao_nome,
        token_com(usuarios["aluno"].id, timedelta(minutes=5), segredo="x" * 40),
    )
    resposta = cliente.get(URL_EU)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "sessao_expirada"


# ---- Entrada e segurança --------------------------------------------------------------------
@pytest.mark.parametrize(
    "corpo",
    [
        {"email": "nao-e-email", "senha": "x"},
        {"email": "aluno@example.com"},
        {"email": "aluno@example.com", "senha": ""},
        {"email": "aluno@example.com", "senha": "a" * 129},
    ],
)
def test_entrada_invalida_responde_422_em_portugues(cliente, corpo):
    resposta = cliente.post(URL_LOGIN, json=corpo)
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "dados_invalidos"


def test_senha_fica_guardada_com_argon2(usuarios, sql):
    (linha,) = sql("SELECT senha_hash FROM usuarios WHERE email = 'aluno@example.com'")
    assert linha[0].startswith("$argon2")
    assert SENHA not in linha[0]


# ---- Limite de tentativas -------------------------------------------------------------------
def test_limite_por_email_barra_a_sexta_tentativa(cliente, usuarios):
    codigos = [entrar(cliente, "admin@example.com", "errada").status_code for _ in range(5)]
    assert codigos == [401] * 5
    resposta = entrar(cliente, "admin@example.com", "errada")
    assert resposta.status_code == 429
    assert resposta.json()["codigo"] == "muitas_tentativas"
    assert "Aguarde" in resposta.json()["mensagem"]


def test_limite_por_email_vale_tambem_para_quem_acerta_a_senha(cliente, usuarios):
    for _ in range(5):
        entrar(cliente, "admin@example.com")
    assert entrar(cliente, "admin@example.com").status_code == 429


def test_limite_por_ip_e_folgado_para_varias_contas_na_mesma_rede(cliente):
    limite = configuracoes.login_limite_ip_por_minuto
    codigos = [entrar(cliente, f"x{i}@example.com", "errada").status_code for i in range(limite)]
    assert codigos == [401] * limite
    assert entrar(cliente, "outro@example.com", "errada").status_code == 429


def test_varias_contas_entram_do_mesmo_ip_sem_bloqueio(cliente, usuarios):
    for _ in range(3):
        for email in ("admin@example.com", "professor@example.com", "aluno@example.com"):
            assert entrar(cliente, email).status_code == 200


# ---- exigir_papel (usado pelas próximas issues) -------------------------------------
@pytest.fixture
def cliente_com_rota_de_admin():
    app = FastAPI()
    registrar_tratadores_de_erro(app)
    app.include_router(rotas_autenticacao)

    @app.get("/so-admin")
    def so_admin(usuario: Annotated[Usuario, Depends(exigir_papel("admin"))]) -> dict[str, str]:
        return {"nome": usuario.nome}

    with TestClient(app, base_url="https://testserver") as c:
        yield c


def test_exigir_papel_libera_o_papel_certo(cliente_com_rota_de_admin, usuarios):
    entrar(cliente_com_rota_de_admin, "admin@example.com")
    assert cliente_com_rota_de_admin.get("/so-admin").status_code == 200


def test_exigir_papel_recusa_outro_papel_com_403(cliente_com_rota_de_admin, usuarios):
    entrar(cliente_com_rota_de_admin, "aluno@example.com")
    resposta = cliente_com_rota_de_admin.get("/so-admin")
    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "acesso_negado"


def test_exigir_papel_sem_entrar_responde_401(cliente_com_rota_de_admin):
    assert cliente_com_rota_de_admin.get("/so-admin").status_code == 401
