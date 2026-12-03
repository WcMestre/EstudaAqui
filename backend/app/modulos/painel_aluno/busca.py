from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.painel_aluno.consultas import publicacoes_visiveis
from app.modulos.painel_aluno.fontes import FontesConteudo


def buscar(
    sessao: Session,
    fontes: FontesConteudo,
    aluno_id: int,
    termo: str,
    materia_id: int | None,
    pagina: int,
    tamanho: int,
) -> dict:
    termo = termo.strip()
    if len(termo) < 2:
        raise ErroAPI(422, "busca_curta", "Digite pelo menos dois caracteres para buscar.")

    visiveis = publicacoes_visiveis(fontes, aluno_id).subquery()
    literal = termo.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    padrao = func.unaccent(f"%{literal}%")
    correspondentes = select(visiveis).where(
        or_(
            func.unaccent(visiveis.c.titulo).ilike(padrao, escape="\\"),
            func.unaccent(visiveis.c.descricao).ilike(padrao, escape="\\"),
        )
    )
    if materia_id is not None:
        correspondentes = correspondentes.where(visiveis.c.materia_id == materia_id)

    total = sessao.scalar(select(func.count()).select_from(correspondentes.subquery()))
    resultados = sessao.execute(
        correspondentes.order_by(visiveis.c.publicada_em.desc(), visiveis.c.id.desc())
        .offset((pagina - 1) * tamanho)
        .limit(tamanho)
    ).mappings()
    return {"itens": list(resultados), "total": total, "pagina": pagina, "tamanho": tamanho}
