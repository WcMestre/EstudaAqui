"""Rotas de matérias (issue 1.5). O roteador já está registrado em app/main.py."""

from fastapi import APIRouter

roteador = APIRouter(prefix="/api/v1/materias", tags=["matérias"])
