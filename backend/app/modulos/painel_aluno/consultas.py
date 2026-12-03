from sqlalchemy import Select, and_, func, select
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.materias.modelos import Materia
from app.modulos.painel_aluno.fontes import FontesConteudo
from app.modulos.painel_aluno.schemas import PublicacaoResumo, TopicoConteudo


def _turmas_do_aluno(fontes: FontesConteudo, aluno_id: int):
    matriculas = fontes.matriculas
    ofertas = fontes.ofertas
    return (
        select(matriculas.c.turma_id, ofertas.c.materia_id)
        .select_from(matriculas.join(ofertas, matriculas.c.turma_id == ofertas.c.turma_id))
        .where(matriculas.c.aluno_id == aluno_id)
        .subquery()
    )


def publicacoes_visiveis(fontes: FontesConteudo, aluno_id: int) -> Select:
    publicacoes = fontes.publicacoes
    destinos = fontes.destinos
    topicos = fontes.topicos
    turmas = _turmas_do_aluno(fontes, aluno_id)
    autorizada = (
        select(1)
        .select_from(destinos.join(turmas, destinos.c.turma_id == turmas.c.turma_id))
        .where(
            destinos.c.publicacao_id == publicacoes.c.id,
            turmas.c.materia_id == publicacoes.c.materia_id,
        )
        .exists()
    )
    return (
        select(
            publicacoes.c.id,
            publicacoes.c.materia_id,
            Materia.nome.label("materia_nome"),
            topicos.c.id.label("topico_id"),
            topicos.c.titulo.label("topico_titulo"),
            publicacoes.c.tipo,
            publicacoes.c.titulo,
            publicacoes.c.descricao,
            func.coalesce(publicacoes.c.publicar_em, publicacoes.c.criado_em).label("publicada_em"),
        )
        .select_from(publicacoes)
        .join(Materia, Materia.id == publicacoes.c.materia_id)
        .outerjoin(
            topicos,
            and_(topicos.c.id == publicacoes.c.topico_id, topicos.c.materia_id == Materia.id),
        )
        .where(Materia.ativo.is_(True), autorizada, fontes.visibilidade_temporal())
    )


def consultar_conteudo(
    sessao: Session, fontes: FontesConteudo, aluno_id: int, materia_id: int
) -> dict:
    turmas = _turmas_do_aluno(fontes, aluno_id)
    materia = (
        sessao.execute(
            select(Materia.id, Materia.nome, Materia.descricao).where(
                Materia.id == materia_id,
                Materia.ativo.is_(True),
                select(1).where(turmas.c.materia_id == Materia.id).exists(),
            )
        )
        .mappings()
        .one_or_none()
    )
    if materia is None:
        raise ErroAPI(404, "materia_nao_encontrada", "Matéria não encontrada.")

    topicos = {
        topico.id: TopicoConteudo(titulo=topico.titulo, publicacoes=[])
        for topico in sessao.execute(
            select(fontes.topicos.c.id, fontes.topicos.c.titulo)
            .where(fontes.topicos.c.materia_id == materia_id)
            .order_by(fontes.topicos.c.ordem, fontes.topicos.c.id)
        )
    }
    geral = TopicoConteudo(titulo="Geral", publicacoes=[])
    publicacoes = fontes.publicacoes.c
    consulta = (
        publicacoes_visiveis(fontes, aluno_id)
        .where(publicacoes.materia_id == materia_id)
        .order_by(publicacoes.ordem, publicacoes.id)
    )
    for publicacao in sessao.execute(consulta).mappings():
        topico = topicos.get(publicacao["topico_id"], geral)
        topico.publicacoes.append(PublicacaoResumo.model_validate(publicacao))

    return {
        "materia": materia,
        "topicos": [*topicos.values(), *([geral] if geral.publicacoes else [])],
    }
