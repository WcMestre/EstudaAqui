"""GET /api/v1/saude: a API está no ar e consegue falar com o banco?"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.erros import ErroResposta
from app.modulos.saude.schemas import RespostaSaude
from app.modulos.saude.servico import verificar_banco

roteador = APIRouter(prefix="/api/v1", tags=["saúde"])


@roteador.get(
    "/saude",
    response_model=RespostaSaude,
    summary="Verifica se a API e o banco de dados estão funcionando",
    responses={503: {"model": ErroResposta, "description": "Banco de dados indisponível."}},
)
def saude(sessao: Annotated[Session, Depends(obter_sessao)]) -> RespostaSaude:
    verificar_banco(sessao)
    return RespostaSaude(status="ok")
