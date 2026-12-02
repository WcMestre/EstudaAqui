# EstudaAqui — Memória base do projeto

Plataforma web de **gestão de conhecimento** (matérias, turmas, materiais e atividades). Escopo completo e entregas por Sprint em [docs/ESCOPO.md](docs/ESCOPO.md) — **leia antes de implementar qualquer funcionalidade** e mantenha-o atualizado quando o escopo mudar.

Contexto: projeto acadêmico (UNILAGO — Desenvolvimento de Sistemas WEB, P2). Idioma do produto, da documentação e dos commits: **português (Brasil)**.

## Stack

| Camada | Tecnologia |
|---|---|
| Front-end | **Next.js** (React) |
| Back-end | **Python 3.12 + FastAPI** (confirmado na [0.2]) · Uvicorn · SQLAlchemy 2.x · Alembic · Pydantic v2 · driver `psycopg` 3 |
| Banco de dados | **PostgreSQL** |

Estrutura do repositório:

```
EstudaAqui/
├── docs/        # documentação (ESCOPO.md e futuras)
├── frontend/    # aplicação Next.js
├── backend/     # API Python (FastAPI)
└── CLAUDE.md
```

### Back-end: estrutura e convenções ([0.2])

```
backend/
├── app/
│   ├── main.py        # cria o FastAPI, registra tratadores de erro e roteadores
│   ├── config.py      # configuração lida de variáveis de ambiente / .env
│   ├── banco.py       # engine, sessão (obter_sessao) e ModeloBase
│   ├── erros.py       # formato padrão de erro (ErroAPI e atalhos)
│   ├── modelos.py     # importa os modelos de todos os módulos (Alembic e testes)
│   ├── seed.py        # carga inicial: administrador
│   └── modulos/<nome>/{rotas,servico,modelos,schemas}.py
├── migracoes/versions/  # migrações do Alembic (0001, 0002...)
├── scripts/             # utilitários (ex.: preparação do banco e2e)
└── tests/
```

- **Módulo novo** (`app/modulos/<nome>/`): `rotas.py` (só HTTP: valida entrada, chama o serviço), `servico.py` (regras de negócio e permissões), `modelos.py` (tabelas), `schemas.py` (entrada/saída Pydantic). Depois: importe o `modelos.py` em `app/modelos.py`, registre o `roteador` em `app/main.py` (prefixo `/api/v1/<nome>`) e gere a migração.
- **Toda tabela** herda de `ModeloBase` (`app/banco.py`): `id`, `criado_em`, `atualizado_em` e `ativo`. Exclusão é **lógica** (`ativo = false`), nunca `DELETE`. Um teste (`tests/test_convencoes.py`) falha se alguma tabela fugir disso ou se modelos e migrações divergirem.
- **Erros**: sempre `{"codigo": "...", "mensagem": "..."}` (mensagem em português). Nas regras de negócio levante os atalhos de `app/erros.py` (`requisicao_invalida` 400, `nao_autenticado` 401, `acesso_negado` 403, `nao_encontrado` 404, `conflito` 409, `dados_invalidos` 422, `servico_indisponivel` 503); nunca monte o JSON na mão. Falhas inesperadas viram 500 `erro_interno` sem detalhes técnicos.
- **Permissões** são verificadas no serviço/dependências do back-end, nunca só no front (ver invariantes abaixo).
- **Configuração**: só por variáveis de ambiente (`app/config.py`); toda variável nova entra no `.env.example`. Segredo nunca é versionado.
- **Rota de saúde**: `GET /api/v1/saude` → 200 `{"status":"ok"}` com o banco conectado; 503 (`banco_indisponivel`) sem ele.

## Comandos

> Os comandos marcados [0.1] e [0.3] ainda dependem dessas issues serem confirmadas; os marcados [0.2] foram implementados e verificados.

**Gerenciador de dependências do back-end: `uv`** (escolhido na [0.2]; não usamos Poetry). Instala o Python 3.12 fixado em `backend/.python-version` e trava as versões em `backend/uv.lock`, para todos rodarem exatamente o mesmo ambiente.

Pré-requisitos: Docker, [`uv`](https://docs.astral.sh/uv/) e Node 20 (`frontend/.nvmrc`).

| Ação | Comando | Origem |
|---|---|---|
| Variáveis de ambiente | `cp .env.example .env` e `cp frontend/.env.example frontend/.env.local` (troque o `JWT_SEGREDO`) | [0.1] |
| Subir Postgres 16 e Mailpit | `docker compose up -d` (e-mails de desenvolvimento em http://localhost:8025) | [0.1] |
| Back: instalar | `cd backend && uv sync` | [0.2] |
| Back: migrar o banco | `uv run alembic upgrade head` | [0.2] |
| Back: criar migração | `uv run alembic revision --autogenerate -m "descricao"` | [0.2] |
| Back: criar o administrador (seed) | defina `ADMIN_EMAIL`, `ADMIN_SENHA` (e `ADMIN_NOME`) no `.env` e rode `uv run python -m app.seed` — pode repetir, não duplica nem troca a senha | [0.2] |
| Back: rodar | `uv run uvicorn app.main:app --reload` (documentação interativa em http://localhost:8000/docs; saúde em http://localhost:8000/api/v1/saude) | [0.2] |
| Back: testar | `uv run pytest` (usa o banco `estudaaqui_teste`, criado sozinho, e `estudaaqui_teste_migracoes`, descartável; exige o Postgres do `docker compose up -d`) | [0.2] |
| Back: lint e formatação | `uv run ruff check . && uv run ruff format --check .` | [0.2] |
| Front: instalar | `cd frontend && npm ci` | [0.3] |
| Front: rodar | `npm run dev` (http://localhost:3000) | [0.3] |
| Front: testar | `npm test` (Vitest) | [0.3] |
| Front: lint, tipos e formatação | `npm run lint && npm run typecheck && npm run format:check` | [0.3] |
| Ponta a ponta | `npx playwright install --with-deps chromium` (uma vez) e `npm run test:e2e` — exige `docker compose up -d` e `uv` no PATH; usa as portas 3001/8001 e o banco `estudaaqui_e2e` | [0.3] |

## Domínio e regras de negócio (invariantes)

Perfis: **Administrador** (cadastros), **Professor** (responsável por uma matéria), **Aluno** (consulta + responde atividades).

Estas regras valem em **toda** a aplicação e **devem ser garantidas no back-end** (nunca só escondendo botões no front):

1. Cada **matéria** tem exatamente **um professor responsável**; cada professor responde por **uma única matéria** (unicidade nos dois sentidos).
2. Cada **turma** tem várias matérias; uma matéria pode estar em várias turmas. Aluno pode estar em mais de uma turma.
3. **Aluno só acessa matérias das turmas às quais pertence.** Qualquer outro recurso responde como inexistente/proibido.
4. **Professor só administra a própria matéria** (conteúdo, atividades, correções).
5. **Acesso do aluno é consultivo (somente leitura)** — a única escrita permitida a ele é responder questionários e enviar arquivos de atividades liberadas à sua turma, dentro do prazo e das regras da atividade.
6. Todo conteúdo/atividade é publicado para **turmas escolhidas** (subconjunto das turmas que cursam a matéria).
7. Cadastros com histórico são **inativados**, não excluídos (exclusão lógica).
8. Aluno só vê a **própria** nota, resposta e devolutiva.

Tipos de conteúdo: aviso/texto, arquivo, vídeo, link externo, questionário (múltipla escolha, V/F, escrita), entrega de arquivo para avaliação.

## Roadmap (resumo — detalhes em docs/ESCOPO.md)

1. Acesso e cadastros base (login, professores, matérias, turmas, alunos)
2. Painel do professor e publicação de materiais
3. Painel do aluno (consulta)
4. Questionários
5. Entrega de arquivos para avaliação
6. Notas, acompanhamento e fechamento

## Convenções de trabalho

- Branch principal: `main`. Para cada sprint/entrega, preferir branch própria (`sprint-N/descricao`) e integrar via PR.
- Mensagens de commit em português, no imperativo, referenciando a entrega do escopo quando houver (ex.: `Adiciona cadastro de matérias (1.5)`).
- Mudou regra de negócio ou escopo? Atualize `docs/ESCOPO.md` e a seção de invariantes deste arquivo no mesmo commit.
- Não versionar segredos (`.env`, chaves, credenciais); fornecer um `.env.example` quando necessário.
- Documento de escopo é **não técnico** e descreve entregas em nível de usuário; detalhes técnicos ficam neste arquivo ou em `docs/` separados.

## Pontos em aberto (ver docs/ESCOPO.md §5 e §6)

Perfil Administrador assumido; limites de upload; escala de notas; notificações por e-mail; visibilidade de colegas de turma.
