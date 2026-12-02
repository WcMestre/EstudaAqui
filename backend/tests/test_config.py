"""Configuração lida de variáveis de ambiente."""

import pytest
from pydantic import ValidationError

from app.config import Configuracoes


def test_le_as_variaveis_de_ambiente(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@h:5432/banco")
    monkeypatch.setenv("JWT_SEGREDO", "abc")
    monkeypatch.setenv("ADMIN_EMAIL", "chefe@example.com")

    config = Configuracoes()

    assert config.database_url == "postgresql+psycopg://u:p@h:5432/banco"
    assert config.jwt_segredo == "abc"
    assert config.admin_email == "chefe@example.com"


@pytest.mark.parametrize("variavel", ["DATABASE_URL", "JWT_SEGREDO"])
def test_sem_segredos_obrigatorios_a_api_nao_sobe(monkeypatch, variavel):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@h/b")
    monkeypatch.setenv("JWT_SEGREDO", "abc")
    monkeypatch.delenv(variavel)

    with pytest.raises(ValidationError):
        Configuracoes(_env_file=None)


@pytest.mark.parametrize("prefixo", ["postgresql", "postgres"])
def test_url_sem_driver_usa_psycopg(monkeypatch, prefixo):
    monkeypatch.setenv("DATABASE_URL", f"{prefixo}://u:p@h:5432/banco")
    monkeypatch.setenv("JWT_SEGREDO", "abc")

    assert Configuracoes().database_url == "postgresql+psycopg://u:p@h:5432/banco"


def test_variaveis_do_admin_sao_opcionais(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@h/b")
    monkeypatch.setenv("JWT_SEGREDO", "abc")
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.delenv("ADMIN_SENHA", raising=False)

    config = Configuracoes(_env_file=None)

    assert config.admin_email is None
    assert config.admin_senha is None
