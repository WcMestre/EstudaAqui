import pytest


@pytest.fixture(scope="session")
def banco_de_testes() -> None:
    """A suíte unitária não inicializa o PostgreSQL nem roda o Alembic global."""


@pytest.fixture
def tabelas_vazias() -> None:
    """Cada unidade controla o próprio estado, sem o TRUNCATE da suíte de integração."""
