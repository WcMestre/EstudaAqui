# Painel de conteúdo do aluno — Issue #23

O painel usa `GET /api/v1/aluno/materias/{id}/conteudo`. O identificador do aluno vem da sessão, e uma matéria sem vínculo ativo responde `404`. `publicacoes_visiveis` é a consulta base para visualização e busca. Um `EXISTS` exige uma turma que simultaneamente pertença ao aluno, ofereça a matéria e receba a publicação. Assim, uma publicação comum a duas turmas do aluno aparece uma única vez.

## Contrato SQL

Implemente um provedor para `FontesConteudo` e conecte-o em `obter_fontes`. Cada projeção é um `FromClause` do SQLAlchemy com as colunas abaixo. Projete apenas registros e vínculos ativos, preserve os IDs reais e mantenha as projeções sem duplicatas.

| Origem | Projeção | Colunas |
| --- | --- | --- |
| #22 e cadastros de turmas | `matriculas` | `aluno_id, turma_id` |
| #22 e cadastros de turmas | `ofertas` | `turma_id, materia_id` |
| #15 | `topicos` | `id, materia_id, titulo, ordem` |
| #16 e #21 | `publicacoes` | `id, materia_id, topico_id, tipo, titulo, descricao, visivel, publicar_em, criado_em, ordem` |
| #19 | `destinos` | `publicacao_id, turma_id` |

Datas são `timestamptz`. `topico_id` e `publicar_em` podem ser nulos. `ordem` é definida na origem. Na integração da #21, o provedor deve delegar `visibilidade_temporal()` ao filtro oficial de agendamento sobre a projeção de publicações. Enquanto isso a consulta usa o critério da Issue, visível e sem agendamento ou com horário já alcançado.

A API normal retorna `503` enquanto o provedor real não estiver disponível. Os testes conectam projeções SQL simuladas por `dependency_overrides`; o mesmo PostgreSQL executa a consulta e verifica as permissões. Rode `uv run pytest tests/test_painel_aluno.py` e `npm test` para testar o painel.
