from types import SimpleNamespace

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.banco import Base, obter_sessao
from app.config import configuracoes
from app.erros import ErroAPI, registrar_tratadores_de_erro
from app.modulos.professores import servico
from app.modulos.professores.estado import adicionar_estado, estado_conta
from app.modulos.professores.rotas import criar_rotas_administrativas
from app.modulos.professores.schemas import DadosProfessor, NovoProfessor, TrocaSenhaInicial
from app.modulos.usuarios.modelos import Papel, Usuario
from app.modulos.usuarios.seguranca import verificar_senha


@pytest.fixture
def sessao():
    banco = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(banco)
    with banco.begin() as conexao:
        adicionar_estado(Operations(MigrationContext.configure(conexao)))
    with Session(banco, expire_on_commit=False) as sessao:
        yield sessao
    banco.dispose()


def cadastrar(sessao, nome="Joana", email="Joana@example.com"):
    return servico.cadastrar_professor(
        sessao,
        NovoProfessor(nome=nome, email=email, senha_provisoria="senha inicial"),
    )


def conta(sessao, professor):
    return sessao.execute(select(estado_conta).where(estado_conta.c.id == professor.id)).one()


def test_cadastro_normaliza_email_e_restringe_listagem(sessao):
    andrea = cadastrar(sessao, "  Andrea  ")
    cadastrar(sessao, "Bruno", "bruno@example.com")
    sessao.add(
        Usuario(nome="Admin", email="admin@example.com", papel=Papel.ADMIN, senha_hash="hash")
    )
    sessao.commit()
    servico.alterar_situacao(sessao, andrea.id, False)

    assert andrea.email == "joana@example.com"
    assert verificar_senha("senha inicial", andrea.senha_hash)
    assert conta(sessao, andrea).troca_senha_obrigatoria
    assert servico.listar_professores(sessao, 1, 1, None) == ([andrea], 2)
    ativos, total = servico.listar_professores(sessao, 1, 20, True)
    assert [professor.nome for professor in ativos] == ["Bruno"]
    assert total == 1


def test_rejeita_alvo_de_outro_perfil(sessao):
    aluno = Usuario(nome="Aluno", email="aluno@example.com", papel=Papel.ALUNO, senha_hash="hash")
    sessao.add(aluno)
    sessao.commit()
    with pytest.raises(ErroAPI) as falha:
        servico.editar_professor(
            sessao, aluno.id, DadosProfessor(nome="Outro", email="outro@example.com")
        )
    assert falha.value.status == 404


def test_inativacao_e_reativacao_nao_restauram_versao(sessao):
    professor = cadastrar(sessao)
    for ativo in (False, False, True):
        servico.alterar_situacao(sessao, professor.id, ativo)
        assert conta(sessao, professor).versao_sessao == 1
    assert professor.ativo


def test_troca_inicial_valida_senha_e_revoga_sessao(sessao):
    professor = cadastrar(sessao)
    with pytest.raises(ErroAPI, match="senha atual"):
        servico.trocar_senha_inicial(
            sessao,
            professor.id,
            TrocaSenhaInicial(senha_atual="senha errada", nova_senha="nova senha"),
        )
    with pytest.raises(ErroAPI, match="diferente"):
        servico.trocar_senha_inicial(
            sessao,
            professor.id,
            TrocaSenhaInicial(senha_atual="senha inicial", nova_senha="senha inicial"),
        )
    servico.trocar_senha_inicial(
        sessao,
        professor.id,
        TrocaSenhaInicial(senha_atual="senha inicial", nova_senha="nova senha"),
    )
    assert not conta(sessao, professor).troca_senha_obrigatoria
    assert conta(sessao, professor).versao_sessao == 1
    assert verificar_senha("nova senha", professor.senha_hash)


def test_traduz_apenas_conflito_de_email():
    from sqlalchemy.exc import IntegrityError

    erro = IntegrityError(None, None, Exception())
    erro.orig.diag = SimpleNamespace(constraint_name="uq_usuarios_email_sem_caixa")
    with pytest.raises(ErroAPI, match="cadastrado") as falha:
        servico._traduzir_conflito(erro)
    assert falha.value.status == 409


def test_rota_delega_permissao_e_verifica_origem(sessao):
    def exigir_admin():
        raise ErroAPI(403, "acesso_negado", "Acesso negado.")

    app = FastAPI()
    registrar_tratadores_de_erro(app)
    app.include_router(criar_rotas_administrativas(exigir_admin))
    app.dependency_overrides[obter_sessao] = lambda: sessao
    cliente = TestClient(app)
    url = "/api/v1/admin/professores"
    assert cliente.get(url).status_code == 403

    app.dependency_overrides[exigir_admin] = lambda: None
    pedido = {"nome": "Joana", "email": "joana@example.com", "senha_provisoria": "senha inicial"}
    assert cliente.post(url, json=pedido).status_code == 403
    resposta = cliente.post(url, json=pedido, headers={"Origin": configuracoes.frontend_url})
    assert resposta.status_code == 201
    assert resposta.json() == {
        "id": 1,
        "nome": "Joana",
        "email": "joana@example.com",
        "ativo": True,
    }
    assert cliente.get(f"{url}?tamanho=101").status_code == 422
    assert cliente.get(url).json()["itens"] == [resposta.json()]
