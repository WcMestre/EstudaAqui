import pytest
from sqlalchemy.exc import IntegrityError

from tests.usuarios_de_teste import criar_e_logar

ROTA = "/api/v1/admin/materias"


def test_cadastro_troca_responsavel_e_inativa(cliente, criar_usuario):
    admin = criar_e_logar(cliente, criar_usuario, email="admin@example.com", papel="admin")
    primeiro = criar_usuario(email="a@example.com", papel="professor", nome="Ana")
    segundo = criar_usuario(email="b@example.com", papel="professor", nome="Bruno")
    inativo = criar_usuario(email="c@example.com", papel="professor", ativo=False)

    entrada = {"nome": "Banco de Dados", "professor_id": primeiro.id}
    criada = cliente.post(ROTA, json=entrada)
    assert criada.status_code == 201
    materia = f"{ROTA}/{criada.json()['id']}"
    assert cliente.get(materia).json()["professor"]["nome"] == "Ana"
    assert cliente.get(ROTA).json() == [criada.json()]
    assert cliente.post(ROTA, json=entrada).status_code == 409
    assert cliente.post(ROTA, json={**entrada, "professor_id": inativo.id}).status_code == 422
    assert cliente.post(ROTA, json={**entrada, "professor_id": admin.id}).status_code == 422
    opcoes = f"{ROTA}/professores-disponiveis"
    assert [p["id"] for p in cliente.get(opcoes).json()] == [segundo.id]
    assert [
        p["id"] for p in cliente.get(opcoes, params={"materia_id": criada.json()["id"]}).json()
    ] == [primeiro.id, segundo.id]
    editada = cliente.put(materia, json={**entrada, "professor_id": segundo.id})
    assert editada.json()["professor_id"] == segundo.id
    assert cliente.post(ROTA, json=entrada).status_code == 201
    assert cliente.patch(f"{materia}/ativo", json={"ativo": False}).json()["ativo"] is False


def test_banco_impoe_unicidade(sql, criar_usuario):
    professor = criar_usuario(papel="professor")
    inserir = "INSERT INTO materias (nome, descricao, professor_id) VALUES ('A', '', :id)"
    sql(inserir, id=professor.id)
    with pytest.raises(IntegrityError, match="uq_materias_professor_id"):
        sql(inserir, id=professor.id)


def test_autorizacao_do_cadastro(cliente, criar_usuario):
    assert cliente.get(ROTA).status_code == 401
    criar_e_logar(cliente, criar_usuario)
    assert cliente.get(ROTA).status_code == 403
    assert cliente.post(ROTA, json={"nome": "A", "professor_id": 1}).status_code == 403
