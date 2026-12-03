from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.mensagens_validacao import erro_em_portugues
from app.modulos.publicacoes.conteudo import sanitizar_conteudo, validar_url_externa

Titulo = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


class DadosPublicacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: Literal["aviso", "link"]
    titulo: Titulo
    descricao: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] | None = (
        None
    )
    conteudo: Annotated[str, StringConstraints(max_length=50_000)] | None = None
    url: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2083)] | None = None
    topico_id: Annotated[int, Field(gt=0)] | None = None

    @model_validator(mode="after")
    def validar_tipo(self) -> "DadosPublicacao":
        try:
            if self.tipo == "aviso":
                if self.url is not None:
                    raise ValueError("Inclua os links do aviso dentro do conteúdo.")
                self.conteudo = sanitizar_conteudo(self.conteudo or "")
            else:
                if self.conteudo is not None or not self.descricao:
                    raise ValueError("Informe a descrição do link externo.")
                self.url = validar_url_externa(self.url or "")
        except ValueError as erro:
            raise erro_em_portugues(str(erro)) from None
        return self


class Publicacao(BaseModel):
    id: int
    materia_id: int
    topico_id: int | None
    tipo: Literal["aviso", "link", "arquivo", "video"]
    titulo: str
    descricao: str | None
    conteudo: str | None
    url: str | None
    visivel: bool
    publicar_em: datetime | None
    ordem: int
    criado_por: int
    criado_em: datetime
    atualizado_em: datetime
