from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class MateriaEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=150)
    descricao: str = Field(default="", max_length=5000)
    professor_id: PositiveInt


class SituacaoMateria(BaseModel):
    ativo: bool


class ProfessorResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str


class MateriaSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: str
    professor_id: int
    professor: ProfessorResumo
    ativo: bool
