# Cadastro de professores

## Escopo e andamento

A [issue #8](https://github.com/WcMestre/EstudaAqui/issues/8) permite que o administrador consulte, cadastre, edite, inative e reative professores. A criação usa uma senha provisória que o professor precisa trocar no primeiro acesso. O cadastro reutiliza `usuarios` com `papel = 'professor'` e preserva os registros ao inativar contas.

O serviço, as fábricas de roteadores, os componentes e os testes unitários estão preparados. A ativação das rotas e da revisão Alembic depende da autorização e da sessão definitivas da [issue #7](https://github.com/WcMestre/EstudaAqui/issues/7). A [branch de autenticação](https://github.com/WcMestre/EstudaAqui/tree/sprint-1/pessetti-1-1-1-9-2-8) usa o nome `exigir_papel`. Registrar `criar_rotas_administrativas(exigir_papel("admin"))` na montagem da API.

## Estrutura e escrita

- Organizar o módulo `professores` em `rotas.py` para HTTP e permissões, `schemas.py` para entradas e respostas, e `servico.py` para consultas, regras e transações. Reutilizar o modelo `Usuario` e as funções de autenticação e hash.
- Manter a página no App Router. Colocar tabela, formulários e chamadas à API na feature `professores`. Usar o cliente HTTP compartilhado, TanStack Query e os componentes de UI do projeto.
- Usar nomes descritivos em português, tipagem explícita e funções com responsabilidade clara. Explicar nos comentários decisões ou restrições que o código sozinho não mostra.

## API administrativa

As rotas recebem a autorização administrativa na montagem e aplicam `papel = 'professor'` na consulta ao banco. A resposta de professor contém somente `id`, `nome`, `email` e `ativo`. As mutações exigem `Origin` igual ao endereço configurado do front-end.

| Método e rota | Contrato |
|---|---|
| `GET /api/v1/admin/professores` | Retorna `{itens, total, pagina, tamanho}`. Aceita `pagina` a partir de 1, `tamanho` de 1 a 100 com padrão 20 e `ativo` opcional. Ordena por nome e ID. |
| `POST /api/v1/admin/professores` | Recebe `nome`, `email` e `senha_provisoria`. Cria o professor ativo e retorna `201`. |
| `GET /api/v1/admin/professores/{id}` | Retorna o professor ou `404` para ID inexistente ou de outro perfil. |
| `PUT /api/v1/admin/professores/{id}` | Atualiza `nome` e `email`. |
| `PATCH /api/v1/admin/professores/{id}/ativo` | Recebe `ativo` como booleano. Repetir o estado atual mantém o resultado e a versão da sessão. |

Validar nome, e-mail e senha no servidor. Aplicar a política atual de 8 a 128 caracteres para senhas. O PostgreSQL deve garantir unicidade de e-mail entre todos os perfis sem distinguir maiúsculas e minúsculas. Se a base ainda precisar dessa garantia, criar um índice único sobre `lower(email)`. A migração deve parar em caso de conflitos legados e preservar os registros para resolução explícita. Traduzir a violação dessa restrição em `409` com a mensagem “Este e-mail já está cadastrado”, inclusive em requisições concorrentes. Armazenar apenas o hash da senha.

Montar `ListaProfessores` em `/admin/professores` dentro da proteção da #7. Cada ação bem-sucedida atualiza a consulta.

- **Para a [#9](https://github.com/WcMestre/EstudaAqui/issues/9)**, `GET /api/v1/admin/professores?ativo=true&pagina=1&tamanho=20` devolve professores ativos. Usar o `id` como `materias.professor_id`. A #9 aplica a unicidade, filtra professores já vinculados e mantém o professor atual como opção durante a edição.
- **Para a [#13](https://github.com/WcMestre/EstudaAqui/issues/13)**, estender a consulta com `busca` antes da contagem e da paginação. Preservar o formato de resposta adotado aqui.

```json
{"itens":[{"id":7,"nome":"Joana","email":"joana@example.com","ativo":true}],"total":1,"pagina":1,"tamanho":20}
```

## Primeiro acesso e sessões

Criar uma revisão ligada ao `head` vigente e chamar `adicionar_estado(op)` no upgrade e `remover_estado(op)` no downgrade. Declarar as duas colunas e o índice `uq_usuarios_email_sem_caixa` também no metadata do Alembic. Usar `ler_estado_conta(sessao, usuario_id)` na emissão e na conferência da sessão e buscar o e-mail no login com a mesma comparação sem distinção de caixa. Registrar `criar_rota_troca_inicial` com a dependência de sessão que admite a senha pendente. Montar `FormularioTrocaInicial` com o estado lido de `/auth/eu` e expor o link pelo fluxo de login. Na recuperação, limpar a flag na mesma transação da redefinição.

- A migração adiciona `troca_senha_obrigatoria` com valor inicial falso para contas existentes e uma versão de sessão com valor inicial zero. O cadastro de professores ativa a troca obrigatória. JWTs existentes sem a versão são interpretados como versão zero.
- Uma sessão com troca de senha pendente pode consultar a própria sessão, trocar a senha e sair. O front-end direciona o professor para `/trocar-senha-inicial`. Todas as demais rotas protegidas devem recusar esse acesso no servidor.
- `POST /api/v1/auth/trocar-senha-inicial` exige sessão e proteção CSRF. Recebe `senha_atual` e `nova_senha`, verifica a senha atual e exige uma senha nova diferente. Na mesma transação, atualiza o hash e `senha_alterada_em`, limpa a flag e invalida sessões e links de recuperação anteriores. Ao concluir, pede novo login. Completar a redefinição via recuperação também limpa a flag.
- Inativar incrementa a versão da sessão. Cada requisição autenticada consulta o status e a versão da conta. Reativar mantém a versão atual, de modo que o professor precisa entrar novamente e os cookies antigos continuam inválidos.

## Verificação e aceite

1. **API e migração.** Testar os cinco endpoints com `pytest` sobre PostgreSQL. Cobrir acesso anônimo, professor, aluno e administrador, CSRF, IDs de outros perfis, entradas inválidas, paginação, conflito de e-mail com diferença de caixa e concorrência. Verificar a migração em bancos novos e com dados existentes.
2. **Sessões.** Testar acesso restrito com a senha provisória, troca de senha, recuperação e rejeição de sessão anterior. Exercitar inativação com uma sessão aberta e confirmar que ela continua inválida após a reativação.
3. **Interface.** Usar Vitest para formulários, paginação, erros e confirmação. No Playwright, cadastrar um professor como administrador, efetuar o primeiro login, trocar a senha, editar os dados, inativar e reativar. Repetir o roteiro manualmente para o aceite.
4. **Comandos.** Em `backend/`, executar `uv run pytest`, `uv run alembic check`, `uv run ruff check .` e `uv run ruff format --check .`. Em `frontend/`, executar `npm test`, `npm run test:e2e`, `npm run lint`, `npm run typecheck` e `npm run format:check`. Consultar o [guia do repositório](../../CLAUDE.md) para subir o ambiente.

Suíte isolada do PostgreSQL: `uv run pytest tests/unitarios`. O teste do serviço usa SQLite em memória. Concorrência, migração no PostgreSQL e o login integrado precisam da ativação definitiva.
