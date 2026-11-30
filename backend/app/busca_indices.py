"""Índices da busca sem acento, para usar nas migrations (issue [1.9]).

A busca consulta `f_unaccent(coluna) ILIKE '%texto%'`. Um índice comum não ajuda
numa busca por "contém"; por isso usamos GIN com pg_trgm sobre a MESMA expressão
da consulta. Toda migration que cria uma tabela pesquisável (1.4 a 1.7) chama
`criar_indice_busca` para cada coluna buscada.
"""

from alembic.operations import Operations


def criar_indice_busca(op: Operations, tabela: str, coluna: str) -> None:
    op.execute(
        f"CREATE INDEX ix_{tabela}_{coluna}_busca "
        f"ON {tabela} USING gin (f_unaccent({coluna}) gin_trgm_ops)"
    )


def remover_indice_busca(op: Operations, tabela: str, coluna: str) -> None:
    op.execute(f"DROP INDEX IF EXISTS ix_{tabela}_{coluna}_busca")
