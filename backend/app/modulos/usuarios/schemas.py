"""Formatos de saída de usuários (nunca inclui senha nem hash)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str
    papel: str
    ativo: bool
    criado_em: datetime
    atualizado_em: datetime
