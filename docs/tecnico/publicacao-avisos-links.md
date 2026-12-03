# Avisos, links e base de publicações

## Entrega da issue #16

O módulo `publicacoes` fornece editor, formulário, renderização sanitizada, validação de aviso e link, tabela e operações de listagem e gravação. O módulo possui um roteador que ainda precisa ser registrado com as dependências reais da [#14](https://github.com/WcMestre/EstudaAqui/issues/14) e da [#15](https://github.com/WcMestre/EstudaAqui/issues/15).

## Integração no painel do professor

1. Adaptar `materia_do_professor` da #14 para devolver `ContextoPublicacao(materia_id, professor_id, materia_ativa)`. Os IDs vêm da sessão e da consulta feita pelo servidor. A dependência valida o papel antes de criar o contexto.
2. Fornecer a consulta da #15 com a assinatura `(sessao, materia_id, topico_id) -> bool`. Ela verifica que o tópico pertence à mesma matéria usando a sessão da operação. `topico_id=null` indica a seção Geral.
3. Criar a revisão Alembic após as tabelas `materias` e `topicos`. Chamar `criar_tabela_publicacoes(op)` no upgrade e `op.drop_table("publicacoes")` no downgrade. Antes de ativar, conferir o nome e o tipo das chaves das tabelas reais. Chamar `registrar_modelo_publicacoes(Base.metadata)` após importar os modelos reais, para que o `alembic check` reconheça a tabela e seus vínculos. A projeção isolada permite testar o serviço antes dessa integração.
4. Registrar `criar_rotas_publicacoes(dependencia_da_materia, validar_topico)` e montar `FormularioPublicacao` no painel. Passar `topicos` como pares `{id, titulo}` e usar `apiPublicacoes.criar` ou `apiPublicacoes.editar` em `salvar`. Após sucesso, invalidar a consulta de publicações do painel.

## Contrato para as próximas entregas

| Rota | Entrada e saída |
|---|---|
| `GET /api/v1/professor/publicacoes` | Lista da matéria autenticada, ordenada por `ordem` e `id`. |
| `POST /api/v1/professor/publicacoes` | Recebe aviso ou link. Retorna a publicação criada com `201`. |
| `PUT /api/v1/professor/publicacoes/{id}` | Atualiza aviso ou link da matéria autenticada. A consulta é limitada à matéria. |

```json
{"tipo":"aviso","titulo":"Aula","conteudo":"<h2>Unidade 2</h2><p>Leitura em sala.</p>","topico_id":3}
```

```json
{"tipo":"link","titulo":"Referências","descricao":"Leitura complementar","url":"https://example.com/material","topico_id":null}
```

A resposta contém `id`, `materia_id`, `topico_id`, `tipo`, `titulo`, `descricao`, `conteudo`, `url`, `visivel`, `publicar_em`, `ordem`, `criado_por`, `criado_em` e `atualizado_em`. Tentativas de escrever os campos geridos pelo servidor são recusadas com `422`. O formato rico suportado é parágrafo, quebra de linha, negrito, itálico, tachado, títulos, listas e links HTTP(S). O [Tiptap](https://tiptap.dev/docs/editor/getting-started/install/react) edita o HTML, o [nh3](https://nh3.readthedocs.io/en/latest/) o higieniza antes da gravação e o [DOMPurify](https://github.com/cure53/DOMPurify) reaplica a lista permitida na exibição. Links externos abrem com isolamento da janela de origem.

- **[#17](https://github.com/WcMestre/EstudaAqui/issues/17) e [#18](https://github.com/WcMestre/EstudaAqui/issues/18)**. Vincular arquivos por `arquivos.publicacao_id` à mesma tabela. Usar os tipos `arquivo` e `video` nas operações próprias. O formulário e as mutações da #16 aceitam apenas `aviso` e `link`.
- **[#19](https://github.com/WcMestre/EstudaAqui/issues/19)**. Validar turmas e persistir `publicacao_turmas` na mesma transação da publicação quando o requisito de público escolhido entrar em vigor. Os serviços deixam o commit a cargo do chamador para permitir a gravação conjunta.
- **[#21](https://github.com/WcMestre/EstudaAqui/issues/21)**. Usar `publicar_em` com fuso na mesma tabela. Ligar a validação e o filtro de visibilidade compartilhados da branch de agendamento. O editor da #16 preserva os valores de agenda ao editar.
- **[#23](https://github.com/WcMestre/EstudaAqui/issues/23), [#24](https://github.com/WcMestre/EstudaAqui/issues/24) e [#26](https://github.com/WcMestre/EstudaAqui/issues/26)**. Mostrar apenas resultados da consulta autorizada do aluno. Usar `ConteudoFormatado` e `LinkExterno` para os tipos desta issue. A #23 e a #26 podem usar `COALESCE(publicar_em, criado_em)` para a data do conteúdo. A listagem de professor não é a fonte de dados da área do aluno.

## Verificação

Executar `uv run pytest tests/unitarios/test_publicacoes.py` no back-end e `npm test -- src/features/publicacoes` no front-end. Testar em PostgreSQL a revisão, os vínculos, o cruzamento entre matérias e a inclusão de tópicos depois de conectar #14 e #15.
