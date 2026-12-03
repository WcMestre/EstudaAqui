from datetime import datetime

from pydantic import BaseModel


class MateriaResumo(BaseModel):
    id: int
    nome: str
    descricao: str


class PublicacaoResumo(BaseModel):
    id: int
    tipo: str
    titulo: str
    descricao: str
    publicada_em: datetime


class TopicoConteudo(BaseModel):
    titulo: str
    publicacoes: list[PublicacaoResumo]


class ConteudoMateria(BaseModel):
    materia: MateriaResumo
    topicos: list[TopicoConteudo]


class ResultadoBusca(PublicacaoResumo):
    materia_id: int
    materia_nome: str
    topico_titulo: str | None


class PaginaBusca(BaseModel):
    itens: list[ResultadoBusca]
    total: int
    pagina: int
    tamanho: int
