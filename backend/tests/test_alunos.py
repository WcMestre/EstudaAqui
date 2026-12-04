"""Cadastro de alunos pelo administrador (issue [1.7], etapa sem turmas)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from app.modulos.alunos import servico
from tests.usuarios_de_teste import criar_e_logar

ROTA = "/api/v1/admin/alunos"
ENTRADA = {
    "nome": "Maria Souza",
    "email": "maria@example.com",
    "matricula": "2026001",
    "senha_provisoria": "Provisoria123",
}


@pytest.fixture
def admin(cliente, criar_usuario):
    return criar_e_logar(cliente, criar_usuario, email="admin@example.com", papel="admin")


def _novo_aluno(cliente, **mudancas):
    resposta = cliente.post(ROTA, json={**ENTRADA, **mudancas})
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def _logar(email: str, senha: str):
    """Login em um cliente à parte, para não desfazer a sessão do administrador."""
    from app.main import app

    with TestClient(app, base_url="https://testserver") as outro:
        return outro, outro.post("/api/v1/auth/login", json={"email": email, "senha": senha})


# --- cadastro ---------------------------------------------------------------


def test_admin_cria_aluno_e_ele_consegue_entrar_com_a_senha_provisoria(cliente, admin, sql):
    aluno = _novo_aluno(cliente)

    assert aluno == {
        "id": aluno["id"],
        "nome": "Maria Souza",
        "email": "maria@example.com",
        "matricula": "2026001",
        "ativo": True,
    }
    assert "senha" not in str(aluno).lower()
    linha = sql("SELECT papel, senha_hash FROM usuarios WHERE id = :id", id=aluno["id"])[0]
    assert linha[0] == "aluno"
    assert linha[1].startswith("$argon2") and "Provisoria123" not in linha[1]

    _, login = _logar("maria@example.com", "Provisoria123")
    assert login.status_code == 200
    assert login.json()["papel"] == "aluno"


def test_matricula_e_guardada_em_maiusculas(cliente, admin):
    assert _novo_aluno(cliente, matricula="ab-12")["matricula"] == "AB-12"


def test_nome_e_email_sao_limpos_de_espacos(cliente, admin):
    aluno = _novo_aluno(cliente, nome="  Maria Souza  ", email="  maria@example.com ")

    assert aluno["nome"] == "Maria Souza"
    assert aluno["email"] == "maria@example.com"


# --- duplicidade ------------------------------------------------------------


def test_email_duplicado_e_recusado_com_mensagem_clara(cliente, admin):
    _novo_aluno(cliente)

    resposta = cliente.post(ROTA, json={**ENTRADA, "matricula": "OUTRA1"})

    assert resposta.status_code == 409
    assert resposta.json() == {
        "codigo": "email_duplicado",
        "mensagem": "Já existe um usuário com este e-mail.",
    }


def test_email_duplicado_ignora_maiusculas(cliente, admin):
    _novo_aluno(cliente)

    resposta = cliente.post(
        ROTA, json={**ENTRADA, "email": "Maria@Example.com", "matricula": "OUTRA1"}
    )

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "email_duplicado"


def test_email_de_professor_ou_admin_tambem_conta_como_duplicado(cliente, admin):
    resposta = cliente.post(ROTA, json={**ENTRADA, "email": "admin@example.com"})

    assert resposta.status_code == 409


def test_matricula_duplicada_e_recusada_com_mensagem_clara(cliente, admin):
    _novo_aluno(cliente)

    resposta = cliente.post(ROTA, json={**ENTRADA, "email": "outro@example.com"})

    assert resposta.status_code == 409
    assert resposta.json() == {
        "codigo": "matricula_duplicada",
        "mensagem": "Já existe um aluno com esta matrícula.",
    }


def test_matricula_duplicada_ignora_maiusculas(cliente, admin):
    _novo_aluno(cliente, matricula="ab1")

    resposta = cliente.post(ROTA, json={**ENTRADA, "email": "o@example.com", "matricula": "AB1"})

    assert resposta.status_code == 409


def test_corrida_entre_dois_cadastros_ainda_vira_409(cliente, admin, monkeypatch):
    """Se a checagem prévia não pegar (dois pedidos simultâneos), o banco barra e a API traduz."""
    _novo_aluno(cliente)
    monkeypatch.setattr(servico, "_verificar_duplicidade", lambda *a, **k: None)

    por_email = cliente.post(ROTA, json={**ENTRADA, "matricula": "NOVA1"})
    por_matricula = cliente.post(ROTA, json={**ENTRADA, "email": "novo@example.com"})

    assert (por_email.status_code, por_email.json()["codigo"]) == (409, "email_duplicado")
    assert (por_matricula.status_code, por_matricula.json()["codigo"]) == (
        409,
        "matricula_duplicada",
    )


# --- validação --------------------------------------------------------------


@pytest.mark.parametrize(
    "mudanca",
    [
        {"senha_provisoria": "curta"},
        {"email": "isto-nao-e-email"},
        {"matricula": "com espaco"},
        {"matricula": ""},
        {"nome": "   "},
    ],
)
def test_dados_invalidos_sao_422_no_formato_padrao(cliente, admin, mudanca):
    resposta = cliente.post(ROTA, json={**ENTRADA, **mudanca})

    assert resposta.status_code == 422
    assert set(resposta.json()) == {"codigo", "mensagem"}


@pytest.mark.parametrize("campo", list(ENTRADA))
def test_todos_os_campos_sao_obrigatorios(cliente, admin, campo):
    entrada = {k: v for k, v in ENTRADA.items() if k != campo}

    assert cliente.post(ROTA, json=entrada).status_code == 422


# --- consulta e edição ------------------------------------------------------


def test_lista_so_tem_alunos_em_ordem_de_nome(cliente, admin, criar_usuario):
    criar_usuario(email="prof@example.com", papel="professor", nome="Professor")
    _novo_aluno(cliente, nome="Zeca", email="z@example.com", matricula="Z1")
    _novo_aluno(cliente, nome="Ana", email="a@example.com", matricula="A1")

    nomes = [a["nome"] for a in cliente.get(ROTA).json()]

    assert nomes == ["Ana", "Zeca"]


def test_consulta_de_um_aluno(cliente, admin):
    aluno = _novo_aluno(cliente)

    assert cliente.get(f"{ROTA}/{aluno['id']}").json() == aluno


def test_id_de_professor_ou_admin_ou_inexistente_e_404(cliente, admin, criar_usuario):
    professor = criar_usuario(email="prof@example.com", papel="professor")

    for alvo in (professor.id, admin.id, 9999):
        for resposta in (
            cliente.get(f"{ROTA}/{alvo}"),
            cliente.put(
                f"{ROTA}/{alvo}", json={k: ENTRADA[k] for k in ("nome", "email", "matricula")}
            ),
            cliente.patch(f"{ROTA}/{alvo}/ativo", json={"ativo": False}),
        ):
            assert resposta.status_code == 404
            assert resposta.json()["codigo"] == "aluno_nao_encontrado"


def test_editar_aluno(cliente, admin):
    aluno = _novo_aluno(cliente)

    resposta = cliente.put(
        f"{ROTA}/{aluno['id']}",
        json={"nome": "Maria Nova", "email": "nova@example.com", "matricula": "m2"},
    )

    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Maria Nova"
    assert resposta.json()["matricula"] == "M2"
    assert cliente.get(f"{ROTA}/{aluno['id']}").json()["email"] == "nova@example.com"


def test_editar_mantendo_os_proprios_dados_nao_conflita_consigo_mesmo(cliente, admin):
    aluno = _novo_aluno(cliente)

    resposta = cliente.put(
        f"{ROTA}/{aluno['id']}",
        json={"nome": "Outro Nome", "email": ENTRADA["email"], "matricula": ENTRADA["matricula"]},
    )

    assert resposta.status_code == 200


def test_editar_para_email_ou_matricula_de_outro_aluno_e_409(cliente, admin):
    _novo_aluno(cliente)
    outro = _novo_aluno(cliente, email="b@example.com", matricula="B1")
    url = f"{ROTA}/{outro['id']}"

    por_email = cliente.put(url, json={"nome": "B", "email": ENTRADA["email"], "matricula": "B1"})
    por_matricula = cliente.put(
        url, json={"nome": "B", "email": "b@example.com", "matricula": ENTRADA["matricula"]}
    )

    assert por_email.json()["codigo"] == "email_duplicado"
    assert por_matricula.json()["codigo"] == "matricula_duplicada"
    assert por_email.status_code == por_matricula.status_code == 409


# --- inativação -------------------------------------------------------------


def test_aluno_inativado_nao_consegue_entrar_e_o_cadastro_permanece(cliente, admin, sql):
    aluno = _novo_aluno(cliente)

    resposta = cliente.patch(f"{ROTA}/{aluno['id']}/ativo", json={"ativo": False})

    assert resposta.status_code == 200 and resposta.json()["ativo"] is False
    _, login = _logar("maria@example.com", "Provisoria123")
    assert login.status_code == 401
    # histórico permanece: a linha continua lá, só inativa
    assert sql("SELECT ativo FROM usuarios WHERE id = :id", id=aluno["id"]) == [(False,)]
    assert cliente.get(f"{ROTA}/{aluno['id']}").json()["nome"] == "Maria Souza"
    assert [a["id"] for a in cliente.get(ROTA).json()] == [aluno["id"]]


def test_sessao_aberta_de_aluno_inativado_deixa_de_valer(cliente, admin):
    aluno = _novo_aluno(cliente)
    sessao_do_aluno, login = _logar("maria@example.com", "Provisoria123")
    assert login.status_code == 200
    assert sessao_do_aluno.get("/api/v1/auth/eu").status_code == 200

    cliente.patch(f"{ROTA}/{aluno['id']}/ativo", json={"ativo": False})

    assert sessao_do_aluno.get("/api/v1/auth/eu").status_code == 401


def test_reativar_devolve_o_acesso(cliente, admin):
    aluno = _novo_aluno(cliente)
    url = f"{ROTA}/{aluno['id']}/ativo"
    cliente.patch(url, json={"ativo": False})

    cliente.patch(url, json={"ativo": True})

    _, login = _logar("maria@example.com", "Provisoria123")
    assert login.status_code == 200


# --- permissões (no back-end, não só no front) ------------------------------

PEDIDOS = [
    ("get", ROTA, None),
    ("post", ROTA, ENTRADA),
    ("get", f"{ROTA}/1", None),
    ("put", f"{ROTA}/1", {k: ENTRADA[k] for k in ("nome", "email", "matricula")}),
    ("patch", f"{ROTA}/1/ativo", {"ativo": False}),
]


@pytest.mark.parametrize(("metodo", "url", "corpo"), PEDIDOS)
def test_sem_login_toda_rota_responde_401(cliente, metodo, url, corpo):
    resposta = getattr(cliente, metodo)(url, **({"json": corpo} if corpo else {}))

    assert resposta.status_code == 401


@pytest.mark.parametrize("papel", ["professor", "aluno"])
@pytest.mark.parametrize(("metodo", "url", "corpo"), PEDIDOS)
def test_professor_e_aluno_recebem_403_em_toda_rota(
    cliente, criar_usuario, sql, papel, metodo, url, corpo
):
    criar_e_logar(cliente, criar_usuario, email=f"{papel}@example.com", papel=papel)

    resposta = getattr(cliente, metodo)(url, **({"json": corpo} if corpo else {}))

    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "acesso_negado"
    assert sql("SELECT count(*) FROM usuarios WHERE matricula IS NOT NULL") == [(0,)]


# --- regras no banco --------------------------------------------------------


def test_banco_impoe_matricula_unica(sql, criar_usuario):
    inserir = (
        "INSERT INTO usuarios (nome, email, senha_hash, papel, matricula) "
        "VALUES ('A', :email, 'x', 'aluno', '1')"
    )
    sql(inserir, email="a@example.com")

    with pytest.raises(IntegrityError, match="usuarios_matricula_key"):
        sql(inserir, email="b@example.com")


@pytest.mark.parametrize("papel", ["professor", "admin"])
def test_banco_recusa_matricula_em_quem_nao_e_aluno(sql, papel):
    with pytest.raises(IntegrityError, match="matricula_so_de_aluno"):
        sql(
            "INSERT INTO usuarios (nome, email, senha_hash, papel, matricula) "
            "VALUES ('A', 'a@example.com', 'x', :papel, '1')",
            papel=papel,
        )
