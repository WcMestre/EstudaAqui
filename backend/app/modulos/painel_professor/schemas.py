from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modulos.materias.schemas import ProfessorResumo


class TurmaDoPainel(BaseModel):
    id: int
    nome: str
    periodo: str
    total_alunos: int


class ConteudoDoPainel(BaseModel):
    """Resumo de uma publicação; os nomes seguem o schema Publicacao da #37."""

    id: int
    tipo: str
    titulo: str
    criado_em: datetime


class PainelMateria(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: str
    ativo: bool
    # Do professor só saem id e nome (nada de e-mail ou senha_hash).
    professor: ProfessorResumo
    turmas: list[TurmaDoPainel]
    conteudos: list[ConteudoDoPainel]
