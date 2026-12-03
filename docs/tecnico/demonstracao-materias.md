# Demonstração local — Issues #9, #23 e #25

Use um PostgreSQL local iniciado e mantenha as variáveis da documentação do projeto. A demonstração cria o banco isolado `estudaaqui_demo`, aplica as migrações e configura os adaptadores de teste somente no processo de demonstração. O servidor normal continua usando sua configuração habitual.

## Iniciar

Em PowerShell, na pasta `backend`, escolha e defina uma senha local de pelo menos 12 caracteres em `$env:ESTUDAAQUI_DEMO_SENHA`. Execute `uv run python -m scripts.demonstrar_materias`. A API da demonstração escuta em `localhost:8010` e imprime a URL da matéria.

Em outro terminal PowerShell, na pasta `frontend`:

```powershell
$env:NEXT_PUBLIC_API_URL = 'http://localhost:8010'
npm run dev -- --webpack --port 3010
```

Acesse `http://localhost:3010/login`. Use `admin@demo.example.com` ou `aluno@demo.example.com` e a senha definida no terminal. Use duas sessões de navegador separadas para demonstrar os dois perfis. Após entrar, navegue pelo endereço direto da funcionalidade.

1. **Cadastro.** Com o administrador, abra `/admin/materias`. Cadastre uma matéria com Carla, troque para Davi e demonstre que Carla volta à lista de professores disponíveis. Inative sua matéria. Use uma matéria nova na demonstração para preservar o cenário do painel.
2. **Painel.** Com o aluno, abra a URL de Banco de Dados informada pela API. Os tópicos aparecem em ordem e Revisão fica em Geral. Conteúdo oculto, futuro e de outra turma não é exposto.
3. **Busca.** Abra `/aluno` e busque `introducao`. A busca retorna Introdução pelo título e Revisão pela descrição. Abra um resultado e confira o cartão na matéria. Repita a busca dentro da matéria e tente um termo inexistente.

## Integração da busca

`GET /api/v1/aluno/busca?q=...&materia_id=...&pagina=1&tamanho=20` retorna `{itens,total,pagina,tamanho}`. `materia_id` é opcional. A busca adiciona `unaccent` e `ILIKE` à consulta autorizada da #23. Após a integração do painel inicial da #22, mantenha `BuscaConteudo` no topo da página. Os links levam ao cartão da publicação; visualização de anexos e downloads pertencem à #24.

Rode `uv run pytest tests/test_busca_aluno.py` e `npm test` para verificar resultado limitado às turmas, comparação sem acentos, paginação, debounce e destaque. A extensão PostgreSQL `unaccent` é compartilhável com a #13.
