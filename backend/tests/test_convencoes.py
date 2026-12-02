"""Convenções do banco e migrações (issue [0.2]).

- toda tabela tem id, criado_em, atualizado_em e ativo;
- `alembic upgrade head` cria a estrutura do zero e `downgrade base` desfaz;
- os modelos e as migrações não podem divergir (esqueceu de gerar a migração?).
"""

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

import app.modelos  # noqa: F401
from app.banco import Base
from tests.conftest import PASTA_BACKEND, URL_BANCO_TESTE, criar_banco_se_nao_existir

COLUNAS_PADRAO = {"id", "criado_em", "atualizado_em", "ativo"}


@pytest.mark.parametrize("tabela", sorted(Base.metadata.tables))
def test_toda_tabela_tem_as_colunas_padrao(tabela):
    colunas = set(Base.metadata.tables[tabela].columns.keys())

    assert COLUNAS_PADRAO <= colunas, f"Faltam em {tabela}: {COLUNAS_PADRAO - colunas}"


def test_ativo_comeca_verdadeiro_e_datas_sao_preenchidas_pelo_banco(criar_usuario):
    usuario = criar_usuario(email="padrao@example.com")

    assert usuario.ativo is True
    assert usuario.criado_em is not None
    assert usuario.atualizado_em is not None


@pytest.fixture
def banco_vazio():
    """Banco novinho, sem nenhuma tabela, só para provar que as migrações constroem tudo."""
    url = make_url(URL_BANCO_TESTE)
    nome = f"{url.database}_migracoes"
    criar_banco_se_nao_existir(url.set(database=nome).render_as_string(hide_password=False))
    servidor = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    engine = create_engine(url.set(database=nome))
    with engine.begin() as conexao:
        conexao.execute(text("DROP SCHEMA public CASCADE"))
        conexao.execute(text("CREATE SCHEMA public"))
    config = Config(str(PASTA_BACKEND / "alembic.ini"))
    config.attributes["engine"] = engine
    yield config, engine
    engine.dispose()
    with servidor.connect() as conexao:
        conexao.execute(text(f'DROP DATABASE IF EXISTS "{nome}"'))
    servidor.dispose()


def test_upgrade_head_cria_a_estrutura_do_zero(banco_vazio):
    config, engine = banco_vazio

    command.upgrade(config, "head")

    tabelas = set(inspect(engine).get_table_names())
    esperadas = set(Base.metadata.tables) | {"alembic_version"}
    assert tabelas == esperadas


def test_migracoes_e_modelos_estao_sincronizados(banco_vazio):
    config, _ = banco_vazio
    command.upgrade(config, "head")

    # Levanta erro se o autogenerate ainda enxergar diferenças (falta gerar migração).
    command.check(config)


def test_downgrade_base_desfaz_tudo_e_upgrade_roda_de_novo(banco_vazio):
    config, engine = banco_vazio
    command.upgrade(config, "head")

    command.downgrade(config, "base")
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}

    command.upgrade(config, "head")
    assert "usuarios" in inspect(engine).get_table_names()
