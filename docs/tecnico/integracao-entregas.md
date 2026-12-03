# Integração das entregas do EstudaAqui

Os módulos abaixo estão preparados e testáveis isoladamente. As fábricas de roteadores ainda precisam ser ligadas às permissões, aos modelos e às consultas definitivas. Os componentes de UI serão montados nas áreas autenticadas. Nenhuma rota provisória com dados simulados foi adicionada à aplicação.

| Entrega | Depende de | Quem consome |
|---|---|---|
| [#8 — Cadastro de professores](cadastro-professores.md) | [#7 — perfis e proteção](https://github.com/WcMestre/EstudaAqui/issues/7) e a solução de login da [#5](https://github.com/WcMestre/EstudaAqui/issues/5). | [#9 — matérias](https://github.com/WcMestre/EstudaAqui/issues/9) seleciona professores ativos e mantém o vínculo exclusivo. [#13 — busca](https://github.com/WcMestre/EstudaAqui/issues/13) pode acrescentar busca ao contrato paginado. |
| [#16 — Avisos, links e publicações](publicacao-avisos-links.md) | [#14 — matéria do professor](https://github.com/WcMestre/EstudaAqui/issues/14) e [#15 — tópicos](https://github.com/WcMestre/EstudaAqui/issues/15). | [#17 — arquivos](https://github.com/WcMestre/EstudaAqui/issues/17), [#18 — vídeo](https://github.com/WcMestre/EstudaAqui/issues/18), [#19 — turmas](https://github.com/WcMestre/EstudaAqui/issues/19) e [#21 — agenda](https://github.com/WcMestre/EstudaAqui/issues/21) estendem a mesma publicação. |
| [#24 — Visualizar e baixar materiais](materiais-aluno.md) | [#23 — acesso ao conteúdo](https://github.com/WcMestre/EstudaAqui/issues/23), [#17 — storage](https://github.com/WcMestre/EstudaAqui/issues/17) e [#18 — vídeos](https://github.com/WcMestre/EstudaAqui/issues/18). | [#27 — autorização do aluno](https://github.com/WcMestre/EstudaAqui/issues/27) testa o endpoint por turma e perfil. [#28](painel-aluno-responsivo.md) aplica o layout responsivo aos visualizadores. |
| [#28 — Uso em celular](painel-aluno-responsivo.md) | [#22 — painel](https://github.com/WcMestre/EstudaAqui/issues/22), [#23 — matéria](https://github.com/WcMestre/EstudaAqui/issues/23), #24, [#25 — busca](https://github.com/WcMestre/EstudaAqui/issues/25) e [#26 — novidades](https://github.com/WcMestre/EstudaAqui/issues/26). | O layout do aluno recebe a navegação compartilhada. As telas fornecem seus conteúdos e links reais. |

## Estado da revisão

| Entrega | Código publicado | Em revisão | Integração pendente |
|---|---|---|---|
| #8 | `sprint-1/cadastro-professores` | [PR #36](https://github.com/WcMestre/EstudaAqui/pull/36), rascunho com base em `main`. | Conectar perfil e sessão das #7 e #5. Validar o seletor de professores ativos do [PR #33](https://github.com/WcMestre/EstudaAqui/pull/33). |
| #16 | `sprint-2/publicacao-avisos-links` | [PR #37](https://github.com/WcMestre/EstudaAqui/pull/37), rascunho com base na branch da #8. | Conectar matéria e tópicos das #14 e #15 e disponibilizar a publicação para a consulta do [PR #34](https://github.com/WcMestre/EstudaAqui/pull/34). |
| #24 | `sprint-3/visualizar-materiais` | [PR #38](https://github.com/WcMestre/EstudaAqui/pull/38), rascunho com base na branch da #16. | Conectar a consulta autorizada do [PR #34](https://github.com/WcMestre/EstudaAqui/pull/34) e o armazenamento das #17 e #18. |
| #28 | `sprint-3/painel-aluno-responsivo` | [PR #39](https://github.com/WcMestre/EstudaAqui/pull/39), rascunho com base na branch da #24. | Montar o layout nas telas do aluno (#22, #23, #25 e #26) e validar as larguras em navegador. |

## Ordem para conectar

1. **Cadastro e autenticação.** Conectar a autorização da #7 e a troca inicial de senha, aplicar a revisão no `head` vigente e montar os componentes. Em seguida, validar a lista de professores ativos para a #9.
2. **Publicações.** Conectar as consultas de matéria e tópico, incluir a tabela na metadata e aplicar a revisão. Entregar o mesmo `publicacao_id` para as extensões. O aluno só recebe publicação vinculada a turma autorizada, visível e no horário previsto.
3. **Materiais.** Conectar a consulta autorizada e o armazenamento privado. Disponibilizar a rota de leitura e montar os visualizadores dentro dos cartões da #23. Rodar os cenários de acesso da #27 com duas turmas e alunos distintos.
4. **Responsividade.** Montar o layout nas telas do aluno e verificar em navegador a navegação, a mídia e as ações nas três larguras.

Os commits seguem uma sequência de branches. A #8 está em `sprint-1/cadastro-professores`, a #16 em `sprint-2/publicacao-avisos-links`, a #24 em `sprint-3/visualizar-materiais` e a #28 em `sprint-3/painel-aluno-responsivo`. Comparar cada branch com a anterior para revisar apenas seu commit. A primeira tem como base `main`.

## Validação

Rodar os unitários novos e as verificações descritas no [CLAUDE.md](../../CLAUDE.md). Usar os comandos de configuração existentes. A branch não exige novos campos em `.env.example`. A revisão com PostgreSQL, o roteiro manual e os testes de navegador de cada entrega só produzem aceite após a integração dos respectivos componentes.

### GitHub Actions

A primeira execução dos quatro PRs passou no front-end e falhou na preparação dos testes com PostgreSQL. Sem `DATABASE_URL_TESTE`, o pytest usava a credencial padrão do ambiente local. O job de back-end agora define essa variável com as credenciais do serviço do runner e o banco isolado `estudaaqui_teste`, conforme a configuração preparada no [PR #32](https://github.com/WcMestre/EstudaAqui/pull/32).

O ajuste foi aplicado na branch da #8 e propagado às outras três. O front-end e o back-end passaram nos quatro PRs. A suíte de back-end, incluindo os testes com PostgreSQL, passou com 45 testes no #36, 53 no #37, 60 no #38 e 60 no #39. [CI do #36](https://github.com/WcMestre/EstudaAqui/actions/runs/47123209262) · [CI do #37](https://github.com/WcMestre/EstudaAqui/actions/runs/47123207409) · [CI do #38](https://github.com/WcMestre/EstudaAqui/actions/runs/47123209246) · [CI do #39](https://github.com/WcMestre/EstudaAqui/actions/runs/47123211650)

O workflow executa pytest com PostgreSQL e Vitest. O aceite em navegador permanece na etapa de integração.

| Verificação local | Resultado |
|---|---|
| `uv run pytest` com PostgreSQL no ambiente de testes | 60 testes passaram na verificação anterior à inclusão das datas de publicação. |
| `uv run pytest tests/unitarios` | Os 21 testes isolados passaram com as datas de publicação da #16. |
| `npm test` com Node 20 | 25 testes passaram, incluindo 11 novos. |
| Ruff, ESLint, TypeScript e Prettier | Passaram. O ESLint ignorou apenas os relatórios gerados pelo Playwright, e o Prettier respeitou as quebras de linha da cópia local. |
| `uv run alembic check` | Sem diferenças na base ativa. As funções de DDL da #8 e da #16 foram exercitadas em um esquema descartável no PostgreSQL 16, incluindo o índice de e-mail e o vínculo opcional ao tópico. |
| Playwright | A execução anterior foi interrompida por perda da conexão com o PostgreSQL. A validação final de navegador permanece pendente. |
