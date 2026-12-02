"""Importa os modelos de todos os módulos para registrá-los no metadata.

O Alembic (autogenerate) e os testes só enxergam as tabelas dos modelos que
foram importados. Ao criar um modelo novo, adicione o import aqui.
"""

from app.modulos.materias import modelos as _materias
from app.modulos.recuperacao_senha import modelos as _recuperacao_senha
from app.modulos.usuarios import modelos as _usuarios

__all__ = ["_materias", "_recuperacao_senha", "_usuarios"]
