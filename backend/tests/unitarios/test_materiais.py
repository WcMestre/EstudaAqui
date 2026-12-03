from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.banco import obter_sessao
from app.erros import ErroAPI, registrar_tratadores_de_erro
from app.modulos.materiais.arquivos import ArquivoAutorizado
from app.modulos.materiais.rotas import criar_rota_arquivo_aluno
from app.modulos.usuarios.modelos import Usuario

ENDERECO = "/api/v1/aluno/arquivos/4"


@pytest.fixture
def cliente_arquivo(tmp_path):
    (tmp_path / "armazenado").write_bytes(b"0123456789")
    consulta = Mock(return_value=ArquivoAutorizado("Aula.mp4", "armazenado", "video/mp4"))
    sessao = object()

    def exigir_aluno():
        return Usuario(id=10, papel="aluno")

    app = FastAPI()
    registrar_tratadores_de_erro(app)
    app.include_router(criar_rota_arquivo_aluno(exigir_aluno, consulta, tmp_path))
    app.dependency_overrides[obter_sessao] = lambda: sessao
    with TestClient(app) as cliente:
        yield cliente, consulta, sessao, exigir_aluno


def test_video_autorizado_responde_range_e_preserva_nome(cliente_arquivo):
    cliente, consulta, sessao, _ = cliente_arquivo
    resposta = cliente.get(ENDERECO, headers={"Range": "bytes=2-4"})
    consulta.assert_called_once_with(sessao, 10, 4)
    assert resposta.status_code == 206
    assert resposta.content == b"234"
    assert resposta.headers["content-range"] == "bytes 2-4/10"
    assert resposta.headers["content-type"] == "video/mp4"
    assert resposta.headers["content-disposition"] == 'inline; filename="Aula.mp4"'
    assert resposta.headers["x-content-type-options"] == "nosniff"
    assert resposta.headers["cache-control"] == "private, no-store"


def test_baixar_forca_anexo_e_tipo_ativo_tambem(cliente_arquivo):
    cliente, consulta, _, _ = cliente_arquivo
    resposta = cliente.get(f"{ENDERECO}?baixar=1")
    assert resposta.headers["content-disposition"] == 'attachment; filename="Aula.mp4"'
    consulta.return_value = ArquivoAutorizado("arquivo.html", "armazenado", "text/html")
    assert cliente.get(ENDERECO).headers["content-disposition"].startswith("attachment")


def test_consulta_ausente_ou_perfil_invalido_nao_entrega_arquivo(cliente_arquivo):
    cliente, consulta, _, exigir_aluno = cliente_arquivo
    consulta.return_value = None
    assert cliente.get(ENDERECO).status_code == 404
    consulta.reset_mock()

    def rejeitar_perfil():
        raise ErroAPI(403, "acesso_negado", "Acesso negado.")

    cliente.app.dependency_overrides[exigir_aluno] = rejeitar_perfil
    assert cliente.get(ENDERECO).status_code == 403
    consulta.assert_not_called()


@pytest.mark.parametrize("nome", ["../arquivo", "sub/arquivo", r"..\arquivo", "ausente"])
def test_metadado_fora_do_storage_ou_ausente_retorna_404(cliente_arquivo, nome):
    cliente, consulta, _, _ = cliente_arquivo
    consulta.return_value = ArquivoAutorizado("Material.pdf", nome, "application/pdf")
    assert cliente.get(ENDERECO).status_code == 404
