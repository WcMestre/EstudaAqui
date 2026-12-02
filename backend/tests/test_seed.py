"""Seed: cria o administrador a partir do .env e não duplica ao rodar de novo (issue [0.2])."""

import os
import subprocess
import sys

import pytest

from app import seed
from app.config import configuracoes
from tests.conftest import PASTA_BACKEND

EMAIL = "admin.seed@example.com"
SENHA = "SenhaDoAdmin123"


@pytest.fixture
def admin_no_ambiente(monkeypatch):
    monkeypatch.setattr(configuracoes, "admin_nome", "Admin do Seed")
    monkeypatch.setattr(configuracoes, "admin_email", EMAIL)
    monkeypatch.setattr(configuracoes, "admin_senha", SENHA)


def test_seed_cria_o_administrador(admin_no_ambiente, sql, capsys):
    assert seed.main() == 0

    linhas = sql("SELECT nome, email, papel, ativo, senha_hash FROM usuarios")
    assert len(linhas) == 1
    nome, email, papel, ativo, senha_hash = linhas[0]
    assert (nome, email, papel, ativo) == ("Admin do Seed", EMAIL, "admin", True)
    assert senha_hash.startswith("$argon2")
    assert SENHA not in capsys.readouterr().out


def test_seed_rodado_duas_vezes_nao_duplica(admin_no_ambiente, sql, capsys):
    assert seed.main() == 0
    assert seed.main() == 0

    assert sql("SELECT count(*) FROM usuarios") == [(1,)]
    assert "já existe" in capsys.readouterr().out


def test_seed_nao_troca_a_senha_de_admin_existente(admin_no_ambiente, monkeypatch, sql):
    seed.main()
    hash_original = sql("SELECT senha_hash FROM usuarios")[0][0]

    monkeypatch.setattr(configuracoes, "admin_senha", "OutraSenha456")
    seed.main()

    assert sql("SELECT senha_hash FROM usuarios")[0][0] == hash_original


def test_seed_nao_duplica_com_maiusculas_diferentes(admin_no_ambiente, monkeypatch, sql):
    seed.main()

    monkeypatch.setattr(
        configuracoes, "admin_email", EMAIL.upper().replace("@EXAMPLE.COM", "@example.com")
    )
    assert seed.main() == 0

    assert sql("SELECT count(*) FROM usuarios") == [(1,)]


def test_administrador_criado_pelo_seed_consegue_entrar(admin_no_ambiente, cliente):
    seed.main()

    resposta = cliente.post("/api/v1/auth/login", json={"email": EMAIL, "senha": SENHA})

    assert resposta.status_code == 200
    assert resposta.json()["papel"] == "admin"


def test_seed_sem_variaveis_falha_com_orientacao(monkeypatch, sql, capsys):
    monkeypatch.setattr(configuracoes, "admin_email", None)
    monkeypatch.setattr(configuracoes, "admin_senha", None)

    assert seed.main() == 1

    assert "ADMIN_EMAIL" in capsys.readouterr().err
    assert sql("SELECT count(*) FROM usuarios") == [(0,)]


@pytest.mark.parametrize(
    ("email", "senha"),
    [("isto-nao-e-email", SENHA), (EMAIL, "curta")],
)
def test_seed_recusa_email_ou_senha_invalidos(monkeypatch, sql, capsys, email, senha):
    monkeypatch.setattr(configuracoes, "admin_email", email)
    monkeypatch.setattr(configuracoes, "admin_senha", senha)

    assert seed.main() == 1

    assert "Seed recusado" in capsys.readouterr().err
    assert sql("SELECT count(*) FROM usuarios") == [(0,)]


def test_seed_nao_promove_usuario_comum_a_administrador(
    admin_no_ambiente, criar_usuario, sql, capsys
):
    criar_usuario(email=EMAIL, papel="aluno")

    assert seed.main() == 1

    assert "aluno" in capsys.readouterr().err
    assert sql("SELECT papel FROM usuarios") == [("aluno",)]


def test_seed_nao_reativa_administrador_inativo(admin_no_ambiente, criar_usuario, sql, capsys):
    criar_usuario(email=EMAIL, papel="admin", ativo=False)

    assert seed.main() == 0

    assert "inativo" in capsys.readouterr().out
    assert sql("SELECT ativo FROM usuarios") == [(False,)]


def test_comando_python_m_app_seed_e_idempotente(sql):
    """Roda o comando real (`python -m app.seed`) duas vezes, como o desenvolvedor faria."""
    ambiente = {**os.environ, "ADMIN_EMAIL": EMAIL, "ADMIN_SENHA": SENHA, "ADMIN_NOME": "Via CLI"}

    def rodar() -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "app.seed"],
            cwd=PASTA_BACKEND,
            env=ambiente,
            capture_output=True,
            text=True,
            check=False,
        )

    primeira, segunda = rodar(), rodar()

    assert primeira.returncode == 0, primeira.stderr
    assert "criado" in primeira.stdout
    assert segunda.returncode == 0, segunda.stderr
    assert "já existe" in segunda.stdout
    assert sql("SELECT nome, papel FROM usuarios") == [("Via CLI", "admin")]


def test_seed_sem_banco_explica_o_problema_sem_traceback(admin_no_ambiente, monkeypatch, capsys):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine_quebrado = create_engine("postgresql+psycopg://x:x@127.0.0.1:1/x")
    monkeypatch.setattr(seed, "SessaoLocal", sessionmaker(engine_quebrado))

    assert seed.main() == 1

    erro = capsys.readouterr().err
    assert "alembic upgrade head" in erro
    assert "Traceback" not in erro
    engine_quebrado.dispose()
