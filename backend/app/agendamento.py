"""Agendamento de publicações (issue [2.8]) — peças independentes do modelo de [2.3].

Regras
- `publicar_em` é guardado em UTC (timestamptz). Vazio = publicado assim que fica visível.
- O ALUNO só enxerga um conteúdo se:
  visivel = true AND (publicar_em IS NULL OR publicar_em <= now())
  A regra é aplicada na consulta (sem tarefa agendada) e vive em UM só lugar:
  `filtro_visivel_para_aluno`. As issues do aluno ([3.2], [3.4], [3.5]) devem usar só ele.
- Não se agenda para o passado. O horário informado e exibido é o de Brasília.
"""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, BaseModel, ConfigDict, computed_field, field_validator
from sqlalchemy import DateTime, and_, func, or_
from sqlalchemy.orm import Mapped, mapped_column

from app.mensagens_validacao import erro_em_portugues

FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


def agora_utc() -> datetime:
    return datetime.now(UTC)


def _como_utc(valor: datetime) -> datetime:
    """Data sem fuso é tratada como UTC; com fuso é convertida para UTC."""
    if valor.tzinfo is None:
        return valor.replace(tzinfo=UTC)
    return valor.astimezone(UTC)


class AgendavelMixin:
    """Coluna de agendamento para o modelo de publicação de [2.3]:

        class Publicacao(AgendavelMixin, ModeloBase): ...

    O modelo também precisa de uma coluna booleana `visivel` (oculta/reexibe).
    """

    publicar_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


def filtro_visivel_para_aluno(modelo, agora: datetime | None = None):
    """Condição SQL de visibilidade para o aluno.

    Uso: `select(Publicacao).where(filtro_visivel_para_aluno(Publicacao), ...)`.
    `agora` existe só para os testes; em produção fica vazio e vale o now() do banco.
    """
    instante = func.now() if agora is None else _como_utc(agora)
    return and_(
        modelo.visivel.is_(True),
        or_(modelo.publicar_em.is_(None), modelo.publicar_em <= instante),
    )


class StatusPublicacao(StrEnum):
    OCULTO = "oculto"
    AGENDADO = "agendado"
    PUBLICADO = "publicado"


def status_publicacao(
    visivel: bool, publicar_em: datetime | None, agora: datetime | None = None
) -> StatusPublicacao:
    """Status mostrado ao PROFESSOR. Espelha `filtro_visivel_para_aluno` (há teste de paridade)."""
    if not visivel:
        return StatusPublicacao.OCULTO
    if publicar_em is not None and _como_utc(publicar_em) > _como_utc(agora or agora_utc()):
        return StatusPublicacao.AGENDADO
    return StatusPublicacao.PUBLICADO


def validar_publicar_em(valor: datetime | None) -> datetime | None:
    """None = publicar agora. Senão exige fuso horário e recusa datas no passado."""
    if valor is None:
        return None
    if valor.tzinfo is None:
        raise erro_em_portugues(
            "Informe a data e a hora com fuso horário (ex.: 2026-12-25T09:30:00-03:00)."
        )
    em_utc = valor.astimezone(UTC)
    if em_utc <= agora_utc():
        raise erro_em_portugues("Não é possível agendar para uma data no passado.")
    return em_utc


PublicarEm = Annotated[datetime | None, AfterValidator(validar_publicar_em)]


class AgendamentoEntrada(BaseModel):
    """Para herdar nos formulários de publicação: `publicar_em` ausente ou nulo
    significa "Publicar agora"; com valor, "Agendar para"."""

    publicar_em: PublicarEm = None


class AgendamentoSaida(BaseModel):
    """Campos devolvidos ao professor. `publicar_em` sai em UTC ("...Z"); o front
    converte para o horário de Brasília."""

    model_config = ConfigDict(from_attributes=True)

    visivel: bool
    publicar_em: datetime | None = None

    @field_validator("publicar_em")
    @classmethod
    def _em_utc(cls, valor: datetime | None) -> datetime | None:
        return None if valor is None else _como_utc(valor)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def status(self) -> StatusPublicacao:
        return status_publicacao(self.visivel, self.publicar_em)


def para_brasilia(valor: datetime) -> datetime:
    """Converte para o horário de Brasília (textos e logs do servidor)."""
    return _como_utc(valor).astimezone(FUSO_BRASILIA)
