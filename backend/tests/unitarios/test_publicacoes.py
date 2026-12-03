import pytest
from fastapi import FastAPI
from pydantic import ValidationError
from sqlalchemy import Column, Integer, MetaData, Table, create_engine
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.publicacoes import servico
from app.modulos.publicacoes.rotas import criar_rotas_publicacoes
from app.modulos.publicacoes.schemas import DadosPublicacao
from app.modulos.publicacoes.servico import ContextoPublicacao
from app.modulos.publicacoes.tabela import publicacoes, registrar_modelo_publicacoes


@pytest.fixture
def sessao():
    banco = create_engine("sqlite://")
    publicacoes.create(banco)
    with Session(banco) as sessao:
        yield sessao
    banco.dispose()


def _validar_topico(_sessao, materia_id, topico_id):
    return (materia_id, topico_id) == (1, 3)


def _aviso(**campos):
    return DadosPublicacao(tipo="aviso", titulo="Aula", conteudo="<strong>Tema</strong>", **campos)


def test_sanitiza_aviso_e_conserva_formatos_permitidos():
    aviso = DadosPublicacao(
        tipo="aviso",
        titulo="Aula",
        conteudo='<h2>Tema</h2><script>remover()</script><p><a href="https://example.com">Site</a>'
        '<a href="javascript:void(0)">inválido</a></p>',
    )
    assert aviso.conteudo is not None
    assert "<h2>Tema</h2>" in aviso.conteudo
    assert 'href="https://example.com/"' in aviso.conteudo
    assert "script" not in aviso.conteudo
    assert "remover()" not in aviso.conteudo


@pytest.mark.parametrize("url", ["ftp://example.com", "//example.com", "https://u:p@example.com"])
def test_rejeita_link_invalido(url):
    with pytest.raises(ValidationError):
        DadosPublicacao(tipo="link", titulo="Aula", descricao="Material", url=url)


def test_rejeita_aviso_sem_texto_depois_da_sanitizacao():
    with pytest.raises(ValidationError, match="Escreva o conteúdo"):
        DadosPublicacao(
            tipo="aviso", titulo="Aula", conteudo="<p>&nbsp;</p><script>remover()</script>"
        )


def test_somente_materia_da_sessao_e_topico_da_materia(sessao):
    contexto = ContextoPublicacao(materia_id=1, professor_id=7, materia_ativa=True)
    outra_materia = ContextoPublicacao(materia_id=2, professor_id=9, materia_ativa=True)
    publicacao = servico.criar_publicacao(sessao, contexto, _aviso(topico_id=3), _validar_topico)
    assert publicacao.materia_id == 1
    assert publicacao.criado_por == 7
    assert publicacao.criado_em <= publicacao.atualizado_em
    assert servico.listar_publicacoes(sessao, outra_materia) == []
    with pytest.raises(ErroAPI) as falha:
        servico.editar_publicacao(sessao, outra_materia, publicacao.id, _aviso(), _validar_topico)
    assert falha.value.status == 404
    with pytest.raises(ErroAPI) as falha:
        servico.criar_publicacao(sessao, outra_materia, _aviso(topico_id=3), _validar_topico)
    assert falha.value.status == 422


def test_fabrica_registra_contrato_http():
    app = FastAPI()
    app.include_router(
        criar_rotas_publicacoes(lambda: ContextoPublicacao(1, 1, True), _validar_topico)
    )
    rotas = app.openapi()["paths"]
    assert set(rotas["/api/v1/professor/publicacoes"]) == {"get", "post"}
    assert set(rotas["/api/v1/professor/publicacoes/{publicacao_id}"]) == {"put"}


def test_modelo_dos_integradores_preserva_as_chaves_estrangeiras():
    metadata = MetaData()
    for nome in ("usuarios", "materias", "topicos"):
        Table(nome, metadata, Column("id", Integer, primary_key=True))
    tabela = registrar_modelo_publicacoes(metadata)
    assert registrar_modelo_publicacoes(metadata) is tabela
    assert {chave.target_fullname for chave in tabela.foreign_keys} == {
        "usuarios.id",
        "materias.id",
        "topicos.id",
    }
    assert (
        next(chave for chave in tabela.foreign_keys if chave.parent.name == "topico_id").ondelete
        == "SET NULL"
    )
