"""Testes da issue [1.9]: busca, filtro de situação e paginação das listagens."""

from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

import pytest
from alembic import command
from alembic.config import Config
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.banco import SessaoLocal, engine, obter_sessao
from app.erros import registrar_tratadores_de_erro
from app.listagem import Pagina, ParametrosListagem, aplicar_filtros, paginar
from app.modulos.autenticacao.schemas import UsuarioLogado
from app.modulos.usuarios.modelos import Usuario

PASTA_BACKEND = Path(__file__).resolve().parents[2]


@pytest.fixture
def cliente_lista() -> Iterator[TestClient]:
    """Mini-API com uma rota de listagem montada só com as peças da 1.9."""
    app = FastAPI()
    registrar_tratadores_de_erro(app)

    @app.get("/lista", response_model=Pagina[UsuarioLogado])
    def lista(
        parametros: Annotated[ParametrosListagem, Depends()],
        sessao: Annotated[Session, Depends(obter_sessao)],
    ):
        consulta = aplicar_filtros(
            select(Usuario),
            parametros,
            colunas_busca=[Usuario.nome, Usuario.email],
            coluna_ativo=Usuario.ativo,
        )
        return paginar(sessao, consulta, parametros, ordenar_por=[Usuario.nome, Usuario.id])

    with TestClient(app) as cliente:
        yield cliente


@pytest.fixture
def muitos_usuarios() -> None:
    """5 nomes com acento e caixa variados + 35 ativos + 5 inativos = 45 usuários."""
    especiais = ["João da Silva", "JOÃO PEDRO", "Maria José", "Zélia Árvore", "Cássia Ünal"]
    with SessaoLocal() as sessao:
        for i, nome in enumerate(especiais):
            sessao.add(
                Usuario(nome=nome, email=f"esp{i}@escola.com", senha_hash="x", papel="aluno")
            )
        for i in range(35):
            sessao.add(
                Usuario(
                    nome=f"Aluno {i:02d}",
                    email=f"aluno{i:02d}@escola.com",
                    senha_hash="x",
                    papel="aluno",
                )
            )
        for i in range(5):
            sessao.add(
                Usuario(
                    nome=f"Antigo {i}",
                    email=f"antigo{i}@escola.com",
                    senha_hash="x",
                    papel="aluno",
                    ativo=False,
                )
            )
        sessao.commit()


def buscar(cliente: TestClient, **parametros) -> dict:
    resposta = cliente.get("/lista", params=parametros)
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


# ---- formato da resposta ----------------------------------------------------------
def test_resposta_tem_itens_total_pagina_e_tamanho(cliente_lista, muitos_usuarios):
    resultado = buscar(cliente_lista)
    assert set(resultado) == {"itens", "total", "pagina", "tamanho"}
    assert resultado["pagina"] == 1
    assert resultado["tamanho"] == 20


# ---- situação: ativos (padrão), inativos, todos -------------------------------------
def test_por_padrao_lista_so_ativos(cliente_lista, muitos_usuarios):
    resultado = buscar(cliente_lista, tamanho=100)
    assert resultado["total"] == 40
    assert not any(u["nome"].startswith("Antigo") for u in resultado["itens"])


def test_filtro_inativos(cliente_lista, muitos_usuarios):
    resultado = buscar(cliente_lista, ativo="inativos", tamanho=100)
    assert resultado["total"] == 5
    assert all(u["nome"].startswith("Antigo") for u in resultado["itens"])


def test_filtro_todos(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, ativo="todos")["total"] == 45


def test_situacao_invalida_responde_422(cliente_lista):
    resposta = cliente_lista.get("/lista", params={"ativo": "talvez"})
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "dados_invalidos"


# ---- busca: maiúsculas e acentos ------------------------------------------------------
def test_busca_ignora_maiusculas(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, busca="MARIA")["total"] == 1
    assert buscar(cliente_lista, busca="maria josé")["total"] == 1


def test_busca_ignora_acentos_nos_dois_sentidos(cliente_lista, muitos_usuarios):
    # sem acento encontra com acento...
    nomes = {u["nome"] for u in buscar(cliente_lista, busca="joao")["itens"]}
    assert nomes == {"João da Silva", "JOÃO PEDRO"}
    assert buscar(cliente_lista, busca="cassia unal")["total"] == 1
    # ...e com acento encontra sem acento
    assert buscar(cliente_lista, busca="zélia")["total"] == 1
    assert buscar(cliente_lista, busca="Zelia")["total"] == 1


def test_busca_tambem_procura_no_email(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, busca="aluno07@")["total"] == 1


def test_busca_combina_com_a_situacao(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, busca="antigo")["total"] == 0  # padrão = ativos
    assert buscar(cliente_lista, busca="antigo", ativo="inativos")["total"] == 5


@pytest.mark.parametrize("busca", ["%", "_", "Aluno 0_", "\\"])
def test_coringas_do_like_sao_tratados_como_texto(cliente_lista, muitos_usuarios, busca):
    assert buscar(cliente_lista, busca=busca)["total"] == 0


def test_busca_com_aspas_nao_quebra_a_consulta(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, busca="'; DROP TABLE usuarios; --")["total"] == 0
    assert buscar(cliente_lista)["total"] == 40


def test_busca_so_com_espacos_nao_filtra(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, busca="   ")["total"] == buscar(cliente_lista)["total"]


def test_busca_sem_resultado(cliente_lista, muitos_usuarios):
    resultado = buscar(cliente_lista, busca="xyzxyz")
    assert resultado["itens"] == []
    assert resultado["total"] == 0


# ---- paginação ---------------------------------------------------------------------------
def test_paginacao_percorre_tudo_sem_repetir_nem_perder(cliente_lista, muitos_usuarios):
    vistos: list[int] = []
    pagina = 1
    while True:
        resultado = buscar(cliente_lista, pagina=pagina, tamanho=10)
        vistos += [u["id"] for u in resultado["itens"]]
        if len(resultado["itens"]) < 10:
            break
        pagina += 1
    assert len(vistos) == len(set(vistos)) == resultado["total"] == 40


def test_total_nao_muda_com_a_pagina(cliente_lista, muitos_usuarios):
    primeira = buscar(cliente_lista, pagina=1, tamanho=10)["total"]
    assert primeira == buscar(cliente_lista, pagina=3, tamanho=10)["total"] == 40


def test_pagina_alem_do_fim_devolve_lista_vazia_com_o_total(cliente_lista, muitos_usuarios):
    resultado = buscar(cliente_lista, pagina=99, tamanho=10)
    assert resultado["itens"] == []
    assert resultado["total"] == 40


def test_ordem_alfabetica(cliente_lista, muitos_usuarios):
    nomes = [u["nome"] for u in buscar(cliente_lista, tamanho=100)["itens"]]
    assert nomes == sorted(nomes)


def test_tamanho_maximo_100_e_aceito(cliente_lista, muitos_usuarios):
    assert buscar(cliente_lista, tamanho=100)["tamanho"] == 100


@pytest.mark.parametrize(
    ("parametros", "mensagem"),
    [
        ({"tamanho": 101}, "O campo 'tamanho' deve ser no máximo 100."),
        ({"tamanho": 0}, "O campo 'tamanho' deve ser no mínimo 1."),
        ({"pagina": 0}, "O campo 'pagina' deve ser no mínimo 1."),
        ({"pagina": -1}, "O campo 'pagina' deve ser no mínimo 1."),
    ],
)
def test_limites_dos_parametros_dao_mensagem_em_portugues(cliente_lista, parametros, mensagem):
    resposta = cliente_lista.get("/lista", params=parametros)
    assert resposta.status_code == 422
    assert resposta.json() == {"codigo": "dados_invalidos", "mensagem": mensagem}


# ---- migration 0005: função e índices --------------------------------------------------------
def test_indice_gin_e_usado_na_busca():
    with engine.connect() as conexao:
        # com poucas linhas o planejador preferiria varrer a tabela inteira
        conexao.execute(text("SET enable_seqscan = off"))
        plano = "\n".join(
            linha[0]
            for linha in conexao.execute(
                text(
                    "EXPLAIN SELECT id FROM usuarios "
                    "WHERE f_unaccent(nome) ILIKE f_unaccent('%joao%')"
                )
            )
        )
    assert "ix_usuarios_nome_busca" in plano, plano


def test_migration_0005_sobe_e_desce(sql):
    configuracao = Config(str(PASTA_BACKEND / "alembic.ini"))
    contar = "SELECT count(*) FROM pg_proc WHERE proname = 'f_unaccent'"
    try:
        command.downgrade(configuracao, "0004")
        assert sql(contar)[0][0] == 0
        assert (
            sql("SELECT count(*) FROM pg_indexes WHERE indexname LIKE 'ix_usuarios_%_busca'")[0][0]
            == 0
        )
    finally:
        command.upgrade(configuracao, "head")
    assert sql(contar)[0][0] == 1
