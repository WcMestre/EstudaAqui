"""Formatos de entrada e saída do cadastro de alunos (nunca inclui senha nem hash)."""

import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

TAMANHO_MINIMO_SENHA = 8
TAMANHO_MAXIMO_SENHA = 128

Nome = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


class DadosDoAluno(BaseModel):
    """Campos comuns ao cadastro e à edição."""

    model_config = ConfigDict(str_strip_whitespace=True)

    nome: Nome
    email: EmailStr
    matricula: str = Field(min_length=1, max_length=30)

    @field_validator("matricula")
    @classmethod
    def _matricula_padronizada(cls, valor: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", valor):
            raise ValueError("A matrícula deve ter só letras, números, ponto, hífen ou sublinhado.")
        return valor.upper()


class AlunoEntrada(DadosDoAluno):
    """Cadastro: o administrador define uma senha provisória."""

    senha_provisoria: str = Field(min_length=TAMANHO_MINIMO_SENHA, max_length=TAMANHO_MAXIMO_SENHA)


class AlunoEdicao(DadosDoAluno):
    """Edição: não troca senha (o aluno usa 'esqueci minha senha')."""


class SituacaoAluno(BaseModel):
    ativo: bool


class AlunoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: str
    matricula: str | None
    ativo: bool
