# Cadastro de matérias — Issue #9

A matéria referencia `usuarios.id` por `professor_id`. A chave estrangeira garante a existência do usuário e a restrição única impede que o mesmo professor seja responsável por duas matérias. O serviço confere papel e situação com bloqueio da linha do professor. Uma violação da restrição responde `409 professor_ocupado`. Inativar preserva o responsável e o histórico. Trocar o responsável libera o anterior.

## Integração

- **#8, professores.** Continua sendo dona do cadastro de usuários com papel `professor`. Matérias consome a tabela existente. `GET /api/v1/admin/materias/professores-disponiveis?materia_id=...` pertence à #9 e retorna apenas `{id,nome}`, com ativos livres e o responsável atual ativo na edição.
- **#7, autorização.** As rotas dependem de `usuario_atual` e conferem o papel no servidor hoje. Quando a dependência central da #7 for integrada, use-a no roteador administrativo.
- **#10 e #14.** Referenciem `materias.id`. O relacionamento com o professor está em `materias.professor_id`. Consultas de usuários finais devem considerar `materias.ativo`.
- **Migrações paralelas.** A revisão `0005_materias_responsavel` parte de `0004`. Coordene a cadeia Alembic caso outra branch também acrescente uma revisão a partir de `0004`.

Para validar, aplique `uv run alembic upgrade head` no backend e rode `uv run pytest tests/test_materias.py`. No frontend, `npm test` cobre a interface. Com uma sessão administrativa e dois professores ativos de teste, abra `/admin/materias`, cadastre, consulte, troque o responsável e inative a matéria. A API reserva o responsável de matérias inativas enquanto o vínculo existir.
