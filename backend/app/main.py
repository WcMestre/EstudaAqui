"""Ponto de entrada da API. Rodar com: uv run uvicorn app.main:app --reload

Documentação interativa: http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import configuracoes
from app.erros import ErroResposta, registrar_tratadores_de_erro
from app.modulos.autenticacao.rotas import roteador as rotas_autenticacao
from app.modulos.materias.rotas import roteador as rotas_materias
from app.modulos.recuperacao_senha.rotas import roteador as rotas_recuperacao_senha
from app.modulos.saude.rotas import roteador as rotas_saude
from app.modulos.usuarios.rotas import roteador as rotas_usuarios

DESCRICAO = """
API do **EstudaAqui**, plataforma de gestão de conhecimento.

Todo erro tem o mesmo formato: `{"codigo": "...", "mensagem": "..."}`.
`codigo` é estável (o front decide o que fazer com ele) e `mensagem` está em português.
"""

app = FastAPI(
    title="EstudaAqui API",
    version="0.1.0",
    description=DESCRICAO,
    docs_url="/docs",
    # O erro 422 de validação também segue o formato padrão (ver app/erros.py);
    # sem isto a documentação mostraria o formato nativo do FastAPI.
    responses={422: {"model": ErroResposta, "description": "Dados inválidos."}},
)

# O front roda em outro endereço (porta 3000); sem isto o navegador bloqueia
# as chamadas. allow_credentials permite enviar o cookie de sessão.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[configuracoes.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_tratadores_de_erro(app)
app.include_router(rotas_saude)
app.include_router(rotas_autenticacao)
app.include_router(rotas_recuperacao_senha)
app.include_router(rotas_usuarios)
app.include_router(rotas_materias)
