"""Rotas de usuários (cadastro de professores e alunos: issues 1.4 e 1.7).

O roteador já está registrado em app/main.py; as rotas entram aqui.
"""

from fastapi import APIRouter

roteador = APIRouter(prefix="/api/v1/usuarios", tags=["usuários"])
