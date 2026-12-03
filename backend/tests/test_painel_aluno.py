import pytest

from app.main import app
from app.modulos.painel_aluno.fontes import obter_fontes
from tests.fontes_conteudo import fontes_exemplo
from tests.usuarios_de_teste import criar_e_logar


@pytest.fixture
def cenario_aluno(cliente, criar_usuario, sql, monkeypatch):
    aluno = criar_e_logar(cliente, criar_usuario)
    professores = [criar_usuario(email=f"prof{i}@example.com", papel="professor") for i in range(2)]
    inserir = (
        "INSERT INTO materias (nome, descricao, professor_id) VALUES (:nome, '', :id) RETURNING id"
    )
    materia = sql(inserir, nome="Banco de Dados", id=professores[0].id)[0].id
    outra = sql(inserir, nome="Outra", id=professores[1].id)[0].id
    fontes = fontes_exemplo(aluno.id, materia, outra)
    monkeypatch.setitem(app.dependency_overrides, obter_fontes, lambda: fontes)
    return materia, outra


def test_painel_ordena_topicos_e_consulta_apenas_publicacoes_visiveis(cliente, cenario_aluno):
    materia, outra = cenario_aluno
    resposta = cliente.get(f"/api/v1/aluno/materias/{materia}/conteudo")
    assert resposta.status_code == 200, resposta.text
    topicos = resposta.json()["topicos"]
    assert [topico["titulo"] for topico in topicos] == ["Teoria", "Prática", "Geral"]
    assert [[p["id"] for p in topico["publicacoes"]] for topico in topicos] == [[1], [], [2]]
    assert cliente.get(f"/api/v1/aluno/materias/{outra}/conteudo").status_code == 404


def test_painel_bloqueia_papel_errado_e_ausencia_de_sessao(cliente, criar_usuario):
    rota = "/api/v1/aluno/materias/1/conteudo"
    assert cliente.get(rota).status_code == 401
    criar_e_logar(cliente, criar_usuario, papel="professor")
    assert cliente.get(rota).status_code == 403


def test_painel_sem_fontes_reais_falha_fechado(cliente, criar_usuario):
    criar_e_logar(cliente, criar_usuario)
    assert cliente.get("/api/v1/aluno/materias/1/conteudo").status_code == 503
