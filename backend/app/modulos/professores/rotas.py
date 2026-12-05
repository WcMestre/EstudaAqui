from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request, Response
from sqlalchemy.orm import Session

from app.banco import obter_sessao
from app.config import configuracoes
from app.erros import ErroAPI
from app.modulos.autenticacao.sessao import apagar_cookie_sessao
from app.modulos.professores import servico
from app.modulos.professores.schemas import (
    DadosProfessor,
    NovoProfessor,
    PaginaProfessores,
    Professor,
    SituacaoProfessor,
    TrocaSenhaInicial,
)
from app.modulos.usuarios.modelos import Usuario

Banco = Annotated[Session, Depends(obter_sessao)]
Identificador = Annotated[int, Path(gt=0)]


def verificar_origem(request: Request) -> None:
    if request.headers.get("origin") != configuracoes.frontend_url:
        raise ErroAPI(403, "origem_nao_permitida", "Origem da requisição não permitida.")


def criar_rotas_administrativas(exigir_admin: Callable[..., Usuario]) -> APIRouter:
    """Injetar exigir_papel("admin") da #7 e só então registrar na aplicação.

    Todas as rotas recebem a mesma proteção no APIRouter. Nenhuma rota usa
    identidade ou papel enviados pelo cliente. O serviço restringe o alvo a
    professores, inclusive quando um administrador informa um ID válido.
    """
    rotas = APIRouter(
        prefix="/api/v1/admin/professores",
        tags=["professores"],
        dependencies=[Depends(exigir_admin)],
    )
    mutacao = [Depends(verificar_origem)]

    @rotas.get("", response_model=PaginaProfessores)
    def listar(
        sessao: Banco,
        pagina: Annotated[int, Query(ge=1, le=2_147_483_647)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=100)] = 20,
        ativo: bool | None = None,
    ) -> PaginaProfessores:
        itens, total = servico.listar_professores(sessao, pagina, tamanho, ativo)
        return PaginaProfessores(
            itens=[Professor.model_validate(item) for item in itens],
            total=total,
            pagina=pagina,
            tamanho=tamanho,
        )

    @rotas.post("", response_model=Professor, status_code=201, dependencies=mutacao)
    def cadastrar(dados: NovoProfessor, sessao: Banco) -> Usuario:
        return servico.cadastrar_professor(sessao, dados)

    @rotas.get("/{professor_id}", response_model=Professor)
    def consultar(professor_id: Identificador, sessao: Banco) -> Usuario:
        return servico.obter_professor(sessao, professor_id)

    @rotas.put("/{professor_id}", response_model=Professor, dependencies=mutacao)
    def editar(professor_id: Identificador, dados: DadosProfessor, sessao: Banco) -> Usuario:
        return servico.editar_professor(sessao, professor_id, dados)

    @rotas.patch("/{professor_id}/ativo", response_model=Professor, dependencies=mutacao)
    def alterar_situacao(
        professor_id: Identificador, dados: SituacaoProfessor, sessao: Banco
    ) -> Usuario:
        return servico.alterar_situacao(sessao, professor_id, dados.ativo)

    return rotas


def criar_rota_troca_inicial(obter_sessao_autenticada: Callable[..., Usuario]) -> APIRouter:
    """Recebe a dependência que admite sessão válida com senha ainda pendente."""
    rotas = APIRouter(prefix="/api/v1/auth", tags=["autenticação"])

    @rotas.post("/trocar-senha-inicial", status_code=204, dependencies=[Depends(verificar_origem)])
    def trocar_senha(
        dados: TrocaSenhaInicial,
        sessao: Banco,
        usuario: Annotated[Usuario, Depends(obter_sessao_autenticada)],
    ) -> Response:
        servico.trocar_senha_inicial(sessao, usuario.id, dados)
        resposta = Response(status_code=204)
        apagar_cookie_sessao(resposta)
        return resposta

    return rotas
