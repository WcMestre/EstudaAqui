"""Cada módulo de negócio segue a estrutura: rotas, serviço, modelos e schemas."""

import importlib

import pytest
from fastapi import APIRouter

MODULOS_COM_ESTRUTURA_COMPLETA = ["usuarios", "materias"]
ARQUIVOS = ["rotas", "servico", "modelos", "schemas"]


@pytest.mark.parametrize("arquivo", ARQUIVOS)
@pytest.mark.parametrize("modulo", MODULOS_COM_ESTRUTURA_COMPLETA)
def test_modulo_tem_rotas_servico_modelos_e_schemas(modulo, arquivo):
    importlib.import_module(f"app.modulos.{modulo}.{arquivo}")


@pytest.mark.parametrize("modulo", ["usuarios", "materias", "saude"])
def test_cada_modulo_expoe_um_roteador_sob_api_v1(modulo):
    roteador = importlib.import_module(f"app.modulos.{modulo}.rotas").roteador

    assert isinstance(roteador, APIRouter)
    assert roteador.prefix.startswith("/api/v1")


def test_rota_de_saude_esta_registrada_na_aplicacao(cliente):
    assert "/api/v1/saude" in cliente.get("/openapi.json").json()["paths"]
