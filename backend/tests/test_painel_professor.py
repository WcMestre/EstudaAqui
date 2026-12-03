"""Painel da matéria do professor (issue [2.1]): acesso, isolamento e contrato."""

import re
from typing import Annotated

import pytest
from fastapi import APIRouter, Depends, FastAPI
from fastapi.testclient import TestClient

from app.erros import registrar_tratadores_de_erro
from app.main import app
from app.modulos.autenticacao.rotas import roteador as rotas_autenticacao
from app.modulos.painel_professor.dependencias import ContextoProfessor, exigir_materia_ativa
from tests.usuarios_de_teste import criar_e_logar

ROTA = "/api/v1/professor/materia"
PREFIXO = "/api/v1/professor"
SEM_MATERIA = {
    "codigo": "professor_sem_materia",
    "mensagem": "Você ainda não é responsável por nenhuma matéria. Procure o administrador.",
}


@pytest.fixture
def criar_materia(sql):
    def _criar(professor_id: int, nome: str = "Banco de Dados", ativo: bool = True) -> int:
        [(materia_id,)] = sql(
            "INSERT INTO materias (nome, descricao, professor_id, ativo) "
            "VALUES (:nome, 'Descrição', :professor_id, :ativo) RETURNING id",
            nome=nome,
            professor_id=professor_id,
            ativo=ativo,
        )
        return materia_id

    return _criar


@pytest.fixture
def dois_professores(cliente, criar_usuario, criar_materia):
    """Professor A logado; professor B com outra matéria cadastrada."""
    b = criar_usuario(email="b@example.com", papel="professor", nome="Bruno")
    materia_b = criar_materia(b.id, nome="Redes")
    a = criar_e_logar(cliente, criar_usuario, email="a@example.com", papel="professor", nome="Ana")
    materia_a = criar_materia(a.id, nome="Banco de Dados")
    return a, materia_a, b, materia_b


# --- Matriz de acesso -------------------------------------------------------


def test_sem_login_recebe_401(cliente):
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "nao_autenticado"


@pytest.mark.parametrize("papel", ["aluno", "admin"])
def test_outros_perfis_recebem_403(cliente, criar_usuario, papel):
    criar_e_logar(cliente, criar_usuario, papel=papel)
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "acesso_negado"


def test_professor_inativado_perde_a_sessao(cliente, criar_usuario, criar_materia, sql):
    professor = criar_e_logar(cliente, criar_usuario, papel="professor")
    criar_materia(professor.id)
    assert cliente.get(ROTA).status_code == 200
    sql("UPDATE usuarios SET ativo = false WHERE id = :id", id=professor.id)
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 401
    assert resposta.json()["codigo"] == "nao_autenticado"


def test_professor_sem_materia_recebe_404_com_orientacao(cliente, criar_usuario):
    criar_e_logar(cliente, criar_usuario, papel="professor")
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 404
    assert resposta.json() == SEM_MATERIA


def test_professor_recebe_somente_a_propria_materia(cliente, dois_professores):
    a, materia_a, _, materia_b = dois_professores
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 200
    assert resposta.json() == {
        "id": materia_a,
        "nome": "Banco de Dados",
        "descricao": "Descrição",
        "ativo": True,
        "professor": {"id": a.id, "nome": "Ana"},
        "turmas": [],
        "conteudos": [],
    }
    assert resposta.json()["id"] != materia_b


def test_materia_inativa_responde_200_com_ativo_false(cliente, criar_usuario, criar_materia):
    professor = criar_e_logar(cliente, criar_usuario, papel="professor")
    criar_materia(professor.id, ativo=False)
    resposta = cliente.get(ROTA)
    assert resposta.status_code == 200
    assert resposta.json()["ativo"] is False


# --- IDOR: nenhum id do cliente é aceito -------------------------------------


@pytest.mark.parametrize("parametro", ["materia_id", "professor_id", "id"])
def test_ids_na_query_sao_ignorados(cliente, dois_professores, parametro):
    _, materia_a, b, materia_b = dois_professores
    for valor in (materia_b, b.id):
        resposta = cliente.get(ROTA, params={parametro: valor})
        assert resposta.status_code == 200
        assert resposta.json()["id"] == materia_a


def test_materia_alheia_e_inexistente_respondem_igual(cliente, dois_professores):
    """Pela URL não dá para distinguir 'é de outro' de 'não existe'."""
    _, materia_a, _, materia_b = dois_professores
    inexistente = materia_b + 1000
    for base in (f"{PREFIXO}/materia", f"{PREFIXO}/materias", "/api/v1/admin/materias"):
        alheia = cliente.get(f"{base}/{materia_b}")
        nada = cliente.get(f"{base}/{inexistente}")
        propria = cliente.get(f"{base}/{materia_a}")
        assert alheia.status_code in (403, 404)
        assert (alheia.status_code, alheia.json()) == (nada.status_code, nada.json())
        assert (alheia.status_code, alheia.json()) == (propria.status_code, propria.json())
        assert "Redes" not in alheia.text


def _operacoes_do_professor():
    """(método, caminho, operação) de cada rota /api/v1/professor/* no OpenAPI.

    Usa o esquema público, e não `app.routes`, para enxergar também as rotas que
    outros módulos (ex.: publicações da #37) registrarem neste prefixo.
    """
    operacoes = [
        (metodo, caminho, operacao)
        for caminho, item in app.openapi()["paths"].items()
        if caminho.startswith(PREFIXO + "/")
        for metodo, operacao in item.items()
    ]
    assert operacoes, "nenhuma rota /api/v1/professor/* registrada"
    return operacoes


def _campos_do_corpo(operacao: dict) -> set[str]:
    esquemas = app.openapi()["components"]["schemas"]
    corpo = operacao.get("requestBody", {}).get("content", {})
    campos = set()
    for conteudo in corpo.values():
        esquema = conteudo["schema"]
        if "$ref" in esquema:
            esquema = esquemas[esquema["$ref"].rsplit("/", 1)[-1]]
        campos |= set(esquema.get("properties", {}))
    return campos


def test_nenhuma_rota_do_professor_aceita_id_de_materia_ou_professor():
    proibidos = {"materia_id", "professor_id", "usuario_id"}
    for metodo, caminho, operacao in _operacoes_do_professor():
        nomes = {parametro["name"] for parametro in operacao.get("parameters", [])}
        nomes |= _campos_do_corpo(operacao)
        assert not nomes & proibidos, f"{metodo} {caminho} recebe {nomes & proibidos}"


def _chamar_todas(cliente):
    for metodo, caminho, _ in _operacoes_do_professor():
        caminho_real = re.sub(r"\{[^}]+\}", "1", caminho)
        yield f"{metodo} {caminho}", cliente.request(metodo.upper(), caminho_real)


def test_todas_as_rotas_do_professor_exigem_perfil_e_materia(cliente, criar_usuario):
    """Prova que materia_do_professor protege cada rota do prefixo."""
    for rota, resposta in _chamar_todas(cliente):
        assert resposta.status_code == 401, rota
    criar_e_logar(cliente, criar_usuario, email="aluno@example.com", papel="aluno")
    for rota, resposta in _chamar_todas(cliente):
        assert resposta.status_code == 403, rota
    criar_e_logar(cliente, criar_usuario, email="prof@example.com", papel="professor")
    for rota, resposta in _chamar_todas(cliente):
        assert (resposta.status_code, resposta.json()) == (404, SEM_MATERIA), rota


def test_servico_recusa_contexto_de_materia_que_nao_e_do_professor(dois_professores):
    """Defesa em profundidade: o serviço refiltra pelo professor da sessão."""
    from app.banco import SessaoLocal
    from app.erros import ErroAPI
    from app.modulos.painel_professor.servico import montar_painel

    a, _, _, materia_b = dois_professores
    contexto = ContextoProfessor(materia_id=materia_b, professor_id=a.id, materia_ativa=True)
    with SessaoLocal() as sessao, pytest.raises(ErroAPI) as erro:
        montar_painel(sessao, contexto)
    assert (erro.value.status, erro.value.codigo) == (404, "professor_sem_materia")


# --- Vazamento de dados ------------------------------------------------------


def test_resposta_nao_vaza_dados_sensiveis(cliente, dois_professores):
    a, _, b, _ = dois_professores
    resposta = cliente.get(ROTA)
    texto = resposta.text
    assert "senha" not in texto
    assert "argon2" not in texto
    assert a.email not in texto
    assert b.email not in texto
    assert "Bruno" not in texto
    assert set(resposta.json()["professor"]) == {"id", "nome"}


# --- exigir_materia_ativa ----------------------------------------------------


@pytest.fixture
def cliente_com_rota_de_escrita():
    """App mínimo com uma rota de escrita protegida, como a #37 vai usar."""
    rotas = APIRouter(prefix=PREFIXO)

    @rotas.post("/escrita-de-teste")
    def escrever(contexto: Annotated[ContextoProfessor, Depends(exigir_materia_ativa)]):
        return {"materia_id": contexto.materia_id, "professor_id": contexto.professor_id}

    app_teste = FastAPI()
    registrar_tratadores_de_erro(app_teste)
    app_teste.include_router(rotas_autenticacao)
    app_teste.include_router(rotas)
    with TestClient(app_teste, base_url="https://testserver") as cliente_http:
        yield cliente_http


def test_exigir_materia_ativa_bloqueia_materia_inativa(
    cliente_com_rota_de_escrita, criar_usuario, criar_materia
):
    professor = criar_e_logar(cliente_com_rota_de_escrita, criar_usuario, papel="professor")
    criar_materia(professor.id, ativo=False)
    resposta = cliente_com_rota_de_escrita.post(f"{PREFIXO}/escrita-de-teste")
    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "materia_inativa"


def test_exigir_materia_ativa_libera_materia_ativa(
    cliente_com_rota_de_escrita, criar_usuario, criar_materia
):
    professor = criar_e_logar(cliente_com_rota_de_escrita, criar_usuario, papel="professor")
    materia_id = criar_materia(professor.id)
    resposta = cliente_com_rota_de_escrita.post(f"{PREFIXO}/escrita-de-teste")
    assert resposta.status_code == 200
    assert resposta.json() == {"materia_id": materia_id, "professor_id": professor.id}


def test_exigir_materia_ativa_mantem_a_matriz_de_acesso(cliente_com_rota_de_escrita, criar_usuario):
    rota = f"{PREFIXO}/escrita-de-teste"
    assert cliente_com_rota_de_escrita.post(rota).status_code == 401
    criar_e_logar(cliente_com_rota_de_escrita, criar_usuario, papel="professor")
    resposta = cliente_com_rota_de_escrita.post(rota)
    assert (resposta.status_code, resposta.json()) == (404, SEM_MATERIA)


# --- Contrato com a #37 -------------------------------------------------------


def test_contexto_tem_os_campos_do_contexto_publicacao():
    from dataclasses import FrozenInstanceError, fields

    assert [campo.name for campo in fields(ContextoProfessor)] == [
        "materia_id",
        "professor_id",
        "materia_ativa",
    ]
    contexto = ContextoProfessor(materia_id=1, professor_id=2, materia_ativa=True)
    with pytest.raises(FrozenInstanceError):
        contexto.materia_id = 3  # type: ignore[misc]


# --- Desempenho --------------------------------------------------------------


def test_painel_usa_numero_constante_de_consultas(cliente, dois_professores):
    """Usuário da sessão, matéria do professor e matéria com o responsável (JOIN)."""
    from sqlalchemy import event

    from app.banco import engine

    consultas = []

    def contar(*argumentos):
        consultas.append(argumentos[2])

    event.listen(engine, "before_cursor_execute", contar)
    try:
        assert cliente.get(ROTA).status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", contar)
    assert len(consultas) == 3, consultas
