"""Demonstração local das Issues #9, #23 e #25 em um banco isolado."""

import os
from pathlib import Path

import uvicorn
from alembic import command
from alembic.config import Config
from dotenv import dotenv_values
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import make_url

BACKEND = Path(__file__).resolve().parents[1]
BANCO_DEMO = "estudaaqui_demo"


def preparar_ambiente() -> None:
    url = make_url(dotenv_values(BACKEND.parent / ".env")["DATABASE_URL"])
    if url.host not in {"localhost", "127.0.0.1", "::1"}:
        raise SystemExit("A demonstração exige PostgreSQL local.")
    servidor = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with servidor.connect() as conexao:
        if not conexao.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :nome"), {"nome": BANCO_DEMO}
        ):
            conexao.execute(text("CREATE DATABASE estudaaqui_demo"))
    servidor.dispose()
    os.environ["DATABASE_URL"] = url.set(database=BANCO_DEMO).render_as_string(hide_password=False)
    os.environ["COOKIE_SESSAO_NOME"] = "estudaaqui_demo_sessao"
    os.environ["FRONTEND_URL"] = "http://localhost:3010"
    os.environ["EMAIL_SUPRIMIR_ENVIO"] = "true"
    command.upgrade(Config(str(BACKEND / "alembic.ini")), "head")


def preparar_dados(senha: str) -> tuple[int, int, int]:
    from app.banco import SessaoLocal
    from app.modulos.materias.modelos import Materia
    from app.modulos.usuarios.modelos import Usuario
    from app.modulos.usuarios.seguranca import gerar_hash_senha

    with SessaoLocal() as sessao:
        usuarios = {}
        for nome, papel in [
            ("Admin", "admin"),
            ("Aluno", "aluno"),
            ("Ana", "professor"),
            ("Bruno", "professor"),
            ("Carla", "professor"),
            ("Davi", "professor"),
        ]:
            email = f"{nome.lower()}@demo.example.com"
            usuario = sessao.scalar(select(Usuario).where(Usuario.email == email))
            if usuario is None:
                usuario = Usuario(
                    nome=nome, email=email, papel=papel, senha_hash=gerar_hash_senha(senha)
                )
                sessao.add(usuario)
            elif papel != "professor":
                usuario.senha_hash = gerar_hash_senha(senha)
            usuarios[nome] = usuario
        sessao.flush()

        materias = []
        for nome, professor in [("Banco de Dados", "Ana"), ("Redes", "Bruno")]:
            materia = sessao.scalar(
                select(Materia).where(Materia.nome == nome).order_by(Materia.id)
            )
            if materia is None:
                materia = Materia(
                    nome=nome, descricao="Conteúdo para demonstração", professor=usuarios[professor]
                )
                sessao.add(materia)
            materias.append(materia)
        sessao.commit()
        return usuarios["Aluno"].id, materias[0].id, materias[1].id


def main() -> None:
    senha = os.environ.get("ESTUDAAQUI_DEMO_SENHA", "")
    if len(senha) < 12:
        raise SystemExit("Defina ESTUDAAQUI_DEMO_SENHA com pelo menos 12 caracteres.")
    preparar_ambiente()
    aluno, materia, outra = preparar_dados(senha)

    from app.main import app
    from app.modulos.painel_aluno.fontes import obter_fontes
    from tests.fontes_conteudo import fontes_exemplo

    fontes = fontes_exemplo(aluno, materia, outra)
    app.dependency_overrides[obter_fontes] = lambda: fontes
    print(f"Matéria de demonstração: http://localhost:3010/aluno/materias/{materia}", flush=True)
    uvicorn.run(app, host="localhost", port=8010)


if __name__ == "__main__":
    main()
