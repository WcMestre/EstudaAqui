"""Formato da resposta da rota de saúde."""

from typing import Literal

from pydantic import BaseModel


class RespostaSaude(BaseModel):
    status: Literal["ok"]
