from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy import insert, select, update
from sqlalchemy.orm import Session

from app.erros import ErroAPI
from app.modulos.publicacoes.schemas import DadosPublicacao, Publicacao
from app.modulos.publicacoes.tabela import publicacoes

ValidadorTopico = Callable[[Session, int, int], bool]


@dataclass(frozen=True)
class ContextoPublicacao:
    """Construído pela #14 com a matéria e a identidade da sessão do professor."""

    materia_id: int
    professor_id: int
    materia_ativa: bool


def listar_publicacoes(sessao: Session, contexto: ContextoPublicacao) -> list[Publicacao]:
    consulta = (
        select(publicacoes)
        .where(publicacoes.c.materia_id == contexto.materia_id)
        .order_by(publicacoes.c.ordem, publicacoes.c.id)
    )
    return [Publicacao.model_validate(linha) for linha in sessao.execute(consulta).mappings()]


def _campos_permitidos(
    sessao: Session,
    contexto: ContextoPublicacao,
    dados: DadosPublicacao,
    validar_topico: ValidadorTopico,
) -> dict[str, str | int | None]:
    if not contexto.materia_ativa:
        raise ErroAPI(403, "materia_inativa", "A matéria está inativa.")
    if dados.topico_id is not None and not validar_topico(
        sessao, contexto.materia_id, dados.topico_id
    ):
        raise ErroAPI(422, "topico_invalido", "O tópico não pertence à matéria do professor.")
    return {
        "tipo": dados.tipo,
        "titulo": dados.titulo,
        "descricao": dados.descricao,
        "conteudo": dados.conteudo,
        "url": dados.url,
        "topico_id": dados.topico_id,
    }


def criar_publicacao(
    sessao: Session,
    contexto: ContextoPublicacao,
    dados: DadosPublicacao,
    validar_topico: ValidadorTopico,
) -> Publicacao:
    campos = _campos_permitidos(sessao, contexto, dados, validar_topico)
    consulta = (
        insert(publicacoes)
        .values(**campos, materia_id=contexto.materia_id, criado_por=contexto.professor_id)
        .returning(publicacoes)
    )
    # O chamador controla o commit. Assim anexos (#17) ou turmas (#19) podem
    # ser gravados na mesma transação e o aluno não vê uma entrega pela metade.
    return Publicacao.model_validate(sessao.execute(consulta).mappings().one())


def editar_publicacao(
    sessao: Session,
    contexto: ContextoPublicacao,
    publicacao_id: int,
    dados: DadosPublicacao,
    validar_topico: ValidadorTopico,
) -> Publicacao:
    campos = _campos_permitidos(sessao, contexto, dados, validar_topico)
    # Não converter publicações de arquivo/vídeo em aviso/link neste endpoint.
    # A #17 e a #18 controlam os anexos; #19 e #21 controlam público e agenda.
    consulta = (
        update(publicacoes)
        .where(
            publicacoes.c.id == publicacao_id,
            publicacoes.c.materia_id == contexto.materia_id,
            publicacoes.c.tipo.in_(("aviso", "link")),
        )
        .values(**campos)
        .returning(publicacoes)
    )
    linha = sessao.execute(consulta).mappings().one_or_none()
    if linha is None:
        raise ErroAPI(404, "publicacao_nao_encontrada", "Publicação não encontrada.")
    return Publicacao.model_validate(linha)
