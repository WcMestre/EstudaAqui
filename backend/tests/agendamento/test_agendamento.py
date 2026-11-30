"""Testes da issue [2.8]: agendar publicação.

Usa uma tabela de mentira (`publicacoes_teste_agendamento`), criada e apagada em
cada teste, porque o modelo real de publicação é da issue [2.3].
"""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Annotated

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Boolean, Integer, String, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

import app.agendamento as agendamento
from app.agendamento import (
    AgendamentoEntrada,
    AgendamentoSaida,
    AgendavelMixin,
    StatusPublicacao,
    filtro_visivel_para_aluno,
    para_brasilia,
    status_publicacao,
)
from app.agendamento_migracao import adicionar_publicar_em, remover_publicar_em
from app.banco import SessaoLocal, engine, obter_sessao
from app.erros import registrar_tratadores_de_erro

AGORA = datetime(2026, 11, 20, 15, 0, 0, tzinfo=UTC)  # 12:00 em Brasília


class BaseDeTeste(DeclarativeBase):
    """Base própria, para a tabela de teste não aparecer no metadata do projeto."""


class PublicacaoTeste(AgendavelMixin, BaseDeTeste):
    __tablename__ = "publicacoes_teste_agendamento"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    titulo: Mapped[str] = mapped_column(String(50))
    visivel: Mapped[bool] = mapped_column(Boolean, default=True)


@pytest.fixture(autouse=True)
def tabela_de_teste() -> Iterator[None]:
    BaseDeTeste.metadata.create_all(engine)
    yield
    BaseDeTeste.metadata.drop_all(engine)


@pytest.fixture
def relogio_fixo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fixa o "agora" da validação e do status em AGORA."""
    monkeypatch.setattr(agendamento, "agora_utc", lambda: AGORA)


@pytest.fixture
def sessao() -> Iterator[Session]:
    with SessaoLocal() as sessao_aberta:
        yield sessao_aberta


def inserir(sessao: Session, titulo: str, publicar_em=None, visivel: bool = True) -> None:
    sessao.add(PublicacaoTeste(titulo=titulo, publicar_em=publicar_em, visivel=visivel))
    sessao.commit()


def titulos_do_aluno(sessao: Session, agora: datetime | None = AGORA) -> list[str]:
    consulta = (
        select(PublicacaoTeste)
        .where(filtro_visivel_para_aluno(PublicacaoTeste, agora))
        .order_by(PublicacaoTeste.id)
    )
    return [p.titulo for p in sessao.scalars(consulta)]


# ---- visibilidade para o aluno ----------------------------------------------------------------
def test_aluno_nao_ve_antes_do_horario_e_ve_depois_sem_acao_do_professor(sessao):
    inserir(sessao, "sem agendamento")
    inserir(sessao, "agendada", publicar_em=AGORA + timedelta(hours=2))

    assert titulos_do_aluno(sessao, AGORA) == ["sem agendamento"]
    um_segundo_antes = AGORA + timedelta(hours=2) - timedelta(seconds=1)
    assert titulos_do_aluno(sessao, um_segundo_antes) == ["sem agendamento"]
    # o relógio anda e nada muda no banco: a publicação passa a aparecer
    assert titulos_do_aluno(sessao, AGORA + timedelta(hours=2)) == ["sem agendamento", "agendada"]
    assert titulos_do_aluno(sessao, AGORA + timedelta(days=1)) == ["sem agendamento", "agendada"]


def test_no_horario_exato_ja_esta_visivel(sessao):
    inserir(sessao, "exata", publicar_em=AGORA)
    assert titulos_do_aluno(sessao) == ["exata"]


def test_oculta_continua_invisivel_mesmo_com_horario_vencido(sessao):
    inserir(sessao, "oculta vencida", publicar_em=AGORA - timedelta(days=1), visivel=False)
    inserir(sessao, "oculta sem data", visivel=False)
    assert titulos_do_aluno(sessao) == []


def test_publicar_em_no_passado_ja_esta_publicada(sessao):
    inserir(sessao, "antiga", publicar_em=AGORA - timedelta(days=30))
    assert titulos_do_aluno(sessao) == ["antiga"]


def test_filtro_usa_o_now_do_banco_quando_nao_recebe_agora(sessao):
    """Caminho de produção."""
    agora = datetime.now(UTC)
    inserir(sessao, "passada", publicar_em=agora - timedelta(days=1))
    inserir(sessao, "futura", publicar_em=agora + timedelta(days=1))
    inserir(sessao, "livre")
    inserir(sessao, "oculta", visivel=False)
    assert titulos_do_aluno(sessao, agora=None) == ["passada", "livre"]


def test_horario_agendado_passa_a_valer_sozinho_no_relogio_do_banco(sessao):
    sessao.add(
        PublicacaoTeste(
            titulo="em 2s", visivel=True, publicar_em=text("now() + interval '2 seconds'")
        )
    )
    sessao.commit()
    assert titulos_do_aluno(sessao, agora=None) == []
    sessao.commit()  # fim da "requisição": o now() do PostgreSQL é fixo dentro de uma transação
    sessao.execute(text("SELECT pg_sleep(2.2)"))
    sessao.commit()
    assert titulos_do_aluno(sessao, agora=None) == ["em 2s"]  # nada foi alterado no banco


def test_fuso_da_sessao_do_banco_nao_muda_o_resultado(sessao):
    inserir(sessao, "futura", publicar_em=datetime.now(UTC) + timedelta(hours=1))
    for fuso in ("UTC", "America/Sao_Paulo", "Asia/Tokyo"):
        sessao.execute(text(f"SET TIME ZONE '{fuso}'"))
        assert titulos_do_aluno(sessao, agora=None) == [], fuso


# ---- status para o professor ------------------------------------------------------------------
@pytest.mark.parametrize(
    ("visivel", "publicar_em", "esperado"),
    [
        (True, None, StatusPublicacao.PUBLICADO),
        (True, AGORA - timedelta(minutes=1), StatusPublicacao.PUBLICADO),
        (True, AGORA, StatusPublicacao.PUBLICADO),
        (True, AGORA + timedelta(seconds=1), StatusPublicacao.AGENDADO),
        (False, None, StatusPublicacao.OCULTO),
        (False, AGORA + timedelta(days=1), StatusPublicacao.OCULTO),
        (False, AGORA - timedelta(days=1), StatusPublicacao.OCULTO),
    ],
)
def test_status_para_o_professor(visivel, publicar_em, esperado):
    assert status_publicacao(visivel, publicar_em, agora=AGORA) == esperado


def test_status_e_filtro_do_aluno_concordam(sessao):
    """O aluno vê exatamente quando o status é 'publicado': a regra não pode divergir."""
    datas = (None, AGORA - timedelta(hours=1), AGORA, AGORA + timedelta(hours=1))
    casos = [(visivel, data) for visivel in (True, False) for data in datas]
    for i, (visivel, data) in enumerate(casos):
        inserir(sessao, f"c{i}", publicar_em=data, visivel=visivel)
    vistos = set(titulos_do_aluno(sessao))
    for i, (visivel, data) in enumerate(casos):
        publicado = status_publicacao(visivel, data, agora=AGORA) == StatusPublicacao.PUBLICADO
        assert (f"c{i}" in vistos) == publicado, (visivel, data)


# ---- validação na entrada ---------------------------------------------------------------------
@pytest.fixture
def cliente_publicar(relogio_fixo) -> Iterator[TestClient]:
    app = FastAPI()
    registrar_tratadores_de_erro(app)

    @app.post("/publicar", response_model=AgendamentoSaida)
    def publicar(
        dados: AgendamentoEntrada, sessao: Annotated[Session, Depends(obter_sessao)]
    ) -> PublicacaoTeste:
        publicacao = PublicacaoTeste(titulo="x", visivel=True, publicar_em=dados.publicar_em)
        sessao.add(publicacao)
        sessao.commit()
        return publicacao

    with TestClient(app) as cliente:
        yield cliente


@pytest.mark.parametrize("corpo", [{}, {"publicar_em": None}])
def test_publicar_agora_sem_o_campo_ou_com_nulo(cliente_publicar, corpo):
    resposta = cliente_publicar.post("/publicar", json=corpo)
    assert resposta.status_code == 200
    assert resposta.json()["publicar_em"] is None
    assert resposta.json()["status"] == "publicado"


def test_agendar_no_futuro_em_horario_de_brasilia_vira_utc(cliente_publicar):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": "2026-11-21T09:30:00-03:00"})
    assert resposta.status_code == 200
    assert resposta.json()["publicar_em"] == "2026-11-21T12:30:00Z"
    assert resposta.json()["status"] == "agendado"


def test_agendar_com_z_e_aceito(cliente_publicar):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": "2026-11-21T12:30:00Z"})
    assert resposta.json()["publicar_em"] == "2026-11-21T12:30:00Z"


@pytest.mark.parametrize(
    "data", ["2026-11-20T11:59:00-03:00", "2026-11-20T12:00:00-03:00", "2020-01-01T00:00:00Z"]
)
def test_nao_permite_agendar_no_passado_nem_exatamente_agora(cliente_publicar, data):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": data})
    assert resposta.status_code == 422
    assert resposta.json() == {
        "codigo": "dados_invalidos",
        "mensagem": "Não é possível agendar para uma data no passado.",
    }


def test_um_segundo_no_futuro_e_aceito(cliente_publicar):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": "2026-11-20T12:00:01-03:00"})
    assert resposta.status_code == 200


def test_data_sem_fuso_horario_e_recusada(cliente_publicar):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": "2026-12-25T09:30:00"})
    assert resposta.status_code == 422
    assert "fuso horário" in resposta.json()["mensagem"]


def test_texto_que_nao_e_data_e_recusado(cliente_publicar):
    resposta = cliente_publicar.post("/publicar", json={"publicar_em": "amanhã de manhã"})
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "dados_invalidos"


# ---- saída e fuso de Brasília -----------------------------------------------------------------
def test_saida_trata_data_sem_fuso_vinda_do_banco_como_utc():
    class Objeto:
        visivel = True
        publicar_em = datetime(2026, 12, 25, 12, 30)  # sem fuso

    saida = AgendamentoSaida.model_validate(Objeto())
    assert saida.publicar_em == datetime(2026, 12, 25, 12, 30, tzinfo=UTC)
    assert "2026-12-25T12:30:00Z" in saida.model_dump_json()


def test_para_brasilia():
    assert para_brasilia(datetime(2026, 12, 25, 12, 30, tzinfo=UTC)).strftime("%d/%m %H:%M") == (
        "25/12 09:30"
    )
    # sem horário de verão desde 2019: mesmo deslocamento o ano inteiro
    assert para_brasilia(datetime(2026, 1, 15, 12, 0, tzinfo=UTC)).hour == 9
    assert para_brasilia(datetime(2026, 7, 15, 12, 0, tzinfo=UTC)).hour == 9


# ---- auxiliar de migration --------------------------------------------------------------------
def test_auxiliar_de_migration_cria_e_remove_a_coluna_timestamptz():
    with engine.begin() as conexao:
        conexao.execute(text("CREATE TABLE publicacoes_sem_coluna (id serial PRIMARY KEY)"))
    try:
        with engine.begin() as conexao, Operations.context(MigrationContext.configure(conexao)):
            from alembic import op

            adicionar_publicar_em(op, "publicacoes_sem_coluna")
        colunas = (
            "SELECT data_type FROM information_schema.columns "
            "WHERE table_name = 'publicacoes_sem_coluna' AND column_name = 'publicar_em'"
        )
        with engine.connect() as conexao:
            assert conexao.scalar(sa.text(colunas)) == "timestamp with time zone"
        with engine.begin() as conexao, Operations.context(MigrationContext.configure(conexao)):
            from alembic import op

            remover_publicar_em(op, "publicacoes_sem_coluna")
        with engine.connect() as conexao:
            assert conexao.scalar(sa.text(colunas)) is None
    finally:
        with engine.begin() as conexao:
            conexao.execute(text("DROP TABLE IF EXISTS publicacoes_sem_coluna"))
