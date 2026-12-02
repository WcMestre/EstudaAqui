"""Carga inicial: cria o usuário administrador a partir de variáveis de ambiente.

    uv run python -m app.seed

Variáveis (no .env): ADMIN_EMAIL, ADMIN_SENHA e, opcionalmente, ADMIN_NOME.

Pode ser executado quantas vezes quiser: se o administrador já existe, nada é
criado nem alterado (a senha atual é preservada). Rode `alembic upgrade head`
antes. A senha nunca é impressa.
"""

import sys

from sqlalchemy.exc import SQLAlchemyError

from app.banco import SessaoLocal
from app.config import configuracoes
from app.erros import ErroAPI
from app.modulos.usuarios.servico import garantir_administrador


def main() -> int:
    if not configuracoes.admin_email or not configuracoes.admin_senha:
        print(
            "Defina ADMIN_EMAIL e ADMIN_SENHA no .env (veja o .env.example) e rode de novo.",
            file=sys.stderr,
        )
        return 1

    try:
        with SessaoLocal() as sessao:
            admin, criado = garantir_administrador(
                sessao,
                nome=configuracoes.admin_nome,
                email=configuracoes.admin_email,
                senha=configuracoes.admin_senha,
            )
            if criado:
                print(f"Administrador criado: {admin.email}")
            elif not admin.ativo:
                print(f"O administrador {admin.email} já existe, mas está inativo. Nada alterado.")
            else:
                print(f"O administrador {admin.email} já existe. Nada alterado.")
    except ErroAPI as erro:
        print(f"Seed recusado: {erro.mensagem}", file=sys.stderr)
        return 1
    except SQLAlchemyError as erro:
        print(
            "Não foi possível gravar no banco. Ele está no ar (docker compose up -d) e as "
            f"migrações foram aplicadas (alembic upgrade head)? Detalhe: {erro.__class__.__name__}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
