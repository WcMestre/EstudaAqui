"""Fontes SQL simuladas, utilizadas nos testes e na demonstração local."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import Boolean, DateTime, Integer, String, column, values

from app.modulos.painel_aluno.fontes import FontesConteudo


def fontes_exemplo(aluno_id: int, materia_id: int, materia_alheia_id: int) -> FontesConteudo:
    agora = datetime.now(UTC)
    passado = agora - timedelta(days=2)
    futuro = agora + timedelta(days=2)
    inteiro = Integer()
    texto = String()
    data = DateTime(timezone=True)
    return FontesConteudo(
        matriculas=values(
            column("aluno_id", inteiro), column("turma_id", inteiro), name="matriculas"
        ).data([(aluno_id, 10), (aluno_id, 11)]),
        ofertas=values(
            column("turma_id", inteiro), column("materia_id", inteiro), name="ofertas"
        ).data([(10, materia_id), (11, materia_id), (20, materia_alheia_id)]),
        topicos=values(
            column("id", inteiro),
            column("materia_id", inteiro),
            column("titulo", texto),
            column("ordem", inteiro),
            name="topicos",
        ).data([(1, materia_id, "Prática", 2), (2, materia_id, "Teoria", 1)]),
        publicacoes=values(
            column("id", inteiro),
            column("materia_id", inteiro),
            column("topico_id", inteiro),
            column("tipo", texto),
            column("titulo", texto),
            column("descricao", texto),
            column("visivel", Boolean()),
            column("publicar_em", data),
            column("criado_em", data),
            column("ordem", inteiro),
            name="publicacoes",
        ).data(
            [
                (
                    1,
                    materia_id,
                    2,
                    "aviso",
                    "Introdução",
                    "Noções de dados",
                    True,
                    passado,
                    passado,
                    1,
                ),
                (
                    2,
                    materia_id,
                    None,
                    "texto",
                    "Revisão",
                    "Introdução aos exercícios",
                    True,
                    None,
                    passado,
                    2,
                ),
                (3, materia_id, 1, "aviso", "Introdução oculta", "", False, None, passado, 3),
                (4, materia_id, 1, "aviso", "Introdução agendada", "", True, futuro, passado, 4),
                (5, materia_id, 1, "aviso", "Introdução exclusiva", "", True, None, passado, 5),
                (
                    6,
                    materia_alheia_id,
                    None,
                    "aviso",
                    "Introdução de outra matéria",
                    "",
                    True,
                    None,
                    passado,
                    6,
                ),
            ]
        ),
        destinos=values(
            column("publicacao_id", inteiro),
            column("turma_id", inteiro),
            name="destinos",
        ).data([(1, 10), (1, 11), (2, 11), (3, 10), (4, 10), (5, 20), (6, 20), (6, 10)]),
    )
