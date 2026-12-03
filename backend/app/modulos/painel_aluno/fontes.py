from dataclasses import dataclass

from sqlalchemy import ColumnElement, FromClause

from app.erros import ErroAPI


@dataclass(frozen=True)
class FontesConteudo:
    """Projeções SQL dos módulos proprietários, com uma linha por entidade ou vínculo."""

    matriculas: FromClause
    ofertas: FromClause
    topicos: FromClause
    publicacoes: FromClause
    destinos: FromClause

    def visibilidade_temporal(self) -> ColumnElement[bool]:
        """Contrato temporário do consumidor até a integração da #21."""
        from sqlalchemy import and_, func, or_

        publicacao = self.publicacoes.c
        return and_(
            publicacao.visivel.is_(True),
            or_(publicacao.publicar_em.is_(None), publicacao.publicar_em <= func.now()),
        )


def obter_fontes() -> FontesConteudo:
    """Ponto de composição das fontes reais. Fixtures são injetadas fora da API normal."""
    raise ErroAPI(
        503,
        "conteudo_indisponivel",
        "O conteúdo das matérias ainda está indisponível.",
    )
