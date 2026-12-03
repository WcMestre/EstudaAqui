# Painel da matéria do professor — Issue #14 [2.1]

O professor logado abre `/professor` e vê a própria matéria, as turmas que a cursam e os conteúdos publicados. A matéria é **sempre derivada da sessão** (`materias.professor_id = usuário logado`). Nenhuma rota `/api/v1/professor/*` recebe id de matéria ou de professor do cliente. Por isso não existe "abrir a matéria de outro professor", nem por URL nem pela API.

## Contrato

`GET /api/v1/professor/materia` → `200`

```json
{
  "id": 7, "nome": "Banco de Dados", "descricao": "...", "ativo": true,
  "professor": { "id": 3, "nome": "Ana" },
  "turmas":    [{ "id": 1, "nome": "3º A", "periodo": "Manhã", "total_alunos": 32 }],
  "conteudos": [{ "id": 9, "tipo": "aviso", "titulo": "Boas-vindas", "criado_em": "..." }]
}
```

Do professor saem só `id` e `nome`. Matéria inativa responde `200` com `"ativo": false`: o painel continua consultável.

| Situação | Status | `codigo` |
|---|---|---|
| Sem login, sessão inválida, usuário inativo ou sessão anterior à troca de senha | 401 | `nao_autenticado` |
| Aluno ou administrador | 403 | `acesso_negado` |
| Professor sem matéria vinculada | 404 | `professor_sem_materia` (orienta a procurar o administrador) |
| Escrita com matéria inativa (`exigir_materia_ativa`) | 409 | `materia_inativa` |

## Dependências (`app/modulos/painel_professor/dependencias.py`)

- **`materia_do_professor`**: confere o papel (`para_papel(Papel.PROFESSOR)`) e busca a matéria pelo usuário da sessão. Devolve `ContextoProfessor(materia_id, professor_id, materia_ativa)`, um dataclass congelado. Fica no roteador, então vale para toda rota nova do prefixo.
- **`exigir_materia_ativa`**: usa a anterior e recusa com 409 quando a matéria está inativa. Use-a em **toda rota de escrita**.

Dois testes protegem o prefixo inteiro pelo esquema OpenAPI, inclusive as rotas que outros módulos registrarem nele. O primeiro falha se alguma rota aceitar `materia_id`, `professor_id` ou `usuario_id` em caminho, query, cabeçalho ou corpo. O segundo falha se alguma rota não responder 401, 403 e 404 `professor_sem_materia` conforme o perfil.

## Pontos de integração

- **#10/#11, turmas e matrículas.** `servico.turmas_da_materia` hoje devolve `[]`. Troque só essa função por **uma** consulta agregada (`JOIN` turma↔matéria, `LEFT JOIN` matrículas ativas, `COUNT … GROUP BY turma`), sem N+1.
- **#16/#37, publicações.** `servico.conteudos_da_materia` hoje devolve `[]`. `ContextoProfessor` tem os mesmos campos do `ContextoPublicacao` da #37: passe `materia_do_professor` a `criar_rotas_publicacoes`. Nas rotas de escrita, prefira `exigir_materia_ativa` (409) à checagem 403 que a #37 faz no serviço, para que o código seja um só. No front, o botão "Nova publicação" fica desabilitado até essa entrega.
- **#7, autorização central.** Troque `para_papel` pela dependência central (`exigir_papel`) quando ela for integrada. O ponto único é `somente_professor`.
- **#30, base do front.** `src/app/professor/page.tsx` só importa `PainelProfessor` de `src/features/painel-professor/`. Em conflito, mantenha a importação.

## Validação

`cd backend && uv run pytest tests/test_painel_professor.py` e `cd frontend && npx vitest run src/features/painel-professor`. Para testar à mão, cadastre uma matéria em `/admin/materias`, entre como o professor responsável e abra `/professor`. Depois inative a matéria e recarregue.
