# EstudaAqui

Site para **gestão de conhecimento**: professores publicam materiais e atividades por matéria; alunos consultam apenas o conteúdo das turmas às quais pertencem.

**Stack:** Next.js (front) · Python + FastAPI (back) · PostgreSQL (banco)

## Documentação

- [Escopo do projeto e entregas por Sprint](docs/ESCOPO.md)
- [Memória base do projeto (regras de negócio, stack, comandos e convenções)](CLAUDE.md)

## Subindo o back-end

```bash
cp .env.example .env            # troque JWT_SEGREDO e defina ADMIN_SENHA
docker compose up -d            # Postgres e Mailpit
cd backend
uv sync
uv run alembic upgrade head     # cria as tabelas
uv run python -m app.seed       # cria o administrador (ADMIN_* do .env)
uv run uvicorn app.main:app --reload
```

- Documentação interativa: http://localhost:8000/docs
- Saúde da API e do banco: http://localhost:8000/api/v1/saude
- Testes: `uv run pytest` · Lint: `uv run ruff check . && uv run ruff format --check .`
