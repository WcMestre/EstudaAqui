"""Formatos de entrada e saída das rotas de login (issue [1.1])."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PedidoLogin(BaseModel):
    email: EmailStr
    # O limite evita gastar processamento do Argon2 com textos enormes.
    senha: str = Field(min_length=1, max_length=128)


class UsuarioLogado(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str
    papel: str
