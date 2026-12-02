"""Modelos de matérias (tabela `materias`, issue 1.5).

Ao criar a tabela, herde de `app.banco.ModeloBase` (traz id, criado_em,
atualizado_em e ativo) e importe este arquivo em app/modelos.py, que já o faz.
Regra do domínio (CLAUDE.md, invariante 1): um professor por matéria e uma
matéria por professor, garantido por restrição única no banco.
"""
