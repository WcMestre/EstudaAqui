from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictBool, StringConstraints

from app.modulos.recuperacao_senha.schemas import TAMANHO_MAXIMO_SENHA, TAMANHO_MINIMO_SENHA

Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]
Senha = Annotated[
    str, StringConstraints(min_length=TAMANHO_MINIMO_SENHA, max_length=TAMANHO_MAXIMO_SENHA)
]


class DadosProfessor(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    nome: Nome
    email: Annotated[EmailStr, Field(max_length=254)]


class NovoProfessor(DadosProfessor):
    senha_provisoria: Senha


class SituacaoProfessor(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ativo: StrictBool


class TrocaSenhaInicial(BaseModel):
    model_config = ConfigDict(extra="forbid")

    senha_atual: Senha
    nova_senha: Senha


class Professor(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str
    ativo: bool


class PaginaProfessores(BaseModel):
    itens: list[Professor]
    total: int
    pagina: int
    tamanho: int
