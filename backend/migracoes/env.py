"""Configuração do Alembic: usa a mesma URL e os mesmos modelos da API."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

import app.modelos  # noqa: F401  (registra as tabelas no metadata, usado pelo autogenerate)
from app.banco import Base
from app.config import configuracoes

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def rodar_offline() -> None:
    """Gera o SQL sem conectar ao banco (alembic upgrade head --sql)."""
    context.configure(
        url=configuracoes.database_url, target_metadata=target_metadata, literal_binds=True
    )
    with context.begin_transaction():
        context.run_migrations()


def rodar_online() -> None:
    # Os testes passam o próprio engine (outro banco) por config.attributes.
    engine_externo = context.config.attributes.get("engine")
    engine = engine_externo or create_engine(configuracoes.database_url)
    with engine.connect() as conexao:
        context.configure(connection=conexao, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
    if engine_externo is None:
        engine.dispose()


if context.is_offline_mode():
    rodar_offline()
else:
    rodar_online()
