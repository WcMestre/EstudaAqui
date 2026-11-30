# Login, listagens do administrador e agendamento de publicações

Guia das issues [1.1] (entrar e sair), [1.9] (buscas e filtros) e [2.8] (agendar publicação).
A [1.9] e a [2.8] entregam só as **peças reutilizáveis**; ligá-las às telas e rotas reais depende das issues [1.4] a [1.7] e [2.3].

## [1.1] Entrar e sair

- **Rotas** (`app/modulos/autenticacao/`): `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/eu`.
- **Sessão:** JWT de `JWT_EXPIRA_MINUTOS` (30) num cookie `HttpOnly`, `Secure`, `SameSite=Lax` (`estudaaqui_sessao`). O JWT **não é revogado no servidor**: depois do "Sair" o token antigo continua válido até vencer, embora o cookie seja apagado.
- **Mensagem única:** e-mail inexistente, senha errada e usuário inativo recebem `credenciais_invalidas` ("E-mail ou senha incorretos."). Um hash fictício iguala o tempo de resposta. O e-mail não diferencia maiúsculas de minúsculas (mesma regra do 1.2).
- **Limite de tentativas** (`limite_tentativas.py`): janelas de 60 s em memória, 30 por IP e 5 por e-mail (`LOGIN_LIMITE_IP_POR_MINUTO`, `LOGIN_LIMITE_EMAIL_POR_MINUTO`); responde 429 `muitas_tentativas`. Toda tentativa conta, acertando a senha ou não. Em memória vale para **uma instância** do servidor; com várias seria preciso Redis. Atrás de proxy reverso, repasse o IP real do cliente.
- **Dois códigos de 401:** `nao_autenticado` (sem cookie) e `sessao_expirada` (cookie que não vale mais: vencido, adulterado, conta inativada ou senha trocada depois do login — regra do 1.2).
- **Proteger rotas:** `Depends(usuario_atual)` e `Depends(exigir_papel("admin", ...))`. A conta é conferida a cada requisição: quem é inativado perde o acesso na hora.
- **Front:** `src/proxy.ts` é só a primeira barreira (a API protege os dados). Sem cookie vai a `/login?proximo=...`; cookie vencido vai a `/login?aviso=sessao-expirada`. Telas protegidas saem com `Cache-Control: no-store`. Qualquer chamada que receba `sessao_expirada` leva ao login (`tratar-sessao.ts`, ligado ao TanStack Query em `providers.tsx`).
- **Cookie entre endereços:** o cookie é criado pela API e o proxy precisa enxergá-lo. Em desenvolvimento vale (cookies não separam portas de `localhost`); em produção o cookie precisa valer também para o domínio do front.
- **Depois de entrar:** `destinoAposLogin` leva à área do papel (`/admin`, `/professor`, `/aluno`) e só volta à página pedida se ela for da própria área.

## [1.9] Listagens do administrador

```python
@roteador.get("", response_model=Pagina[AlunoSaida])
def listar_alunos(
    parametros: Annotated[ParametrosListagem, Depends()],
    sessao: Annotated[Session, Depends(obter_sessao)],
    _: Annotated[Usuario, Depends(exigir_papel("admin"))],     # permissão sempre no back-end
    turma_id: int | None = None,                               # filtro extra (alunos por turma)
):
    consulta = aplicar_filtros(
        select(Aluno).join(Usuario),
        parametros,
        colunas_busca=[Usuario.nome, Usuario.email, Aluno.matricula],
        coluna_ativo=Usuario.ativo,
    )
    if turma_id:
        consulta = consulta.where(Aluno.turma_id == turma_id)
    return paginar(sessao, consulta, parametros, ordenar_por=[Usuario.nome, Usuario.id])
```

- `ordenar_por` é obrigatório e deve terminar numa coluna única (o id); senão a paginação repete ou perde itens.
- A busca usa `f_unaccent(coluna) ILIKE '%texto%'` (função criada pela migration `0005`) e trata `%` e `_` como texto comum.
- **Índices:** na migration que cria cada tabela pesquisável, `criar_indice_busca(op, "materias", "nome")` (e `remover_indice_busca` no `downgrade`). A `0005` já indexa `usuarios.nome` e `usuarios.email`.
- **Front:** `useFiltrosUrl(["turma_id"])` (filtros na URL; a tela precisa estar em `<Suspense>`), `useListagem<T>(caminho, filtros)`, `BarraFiltros` (busca com debounce de 300 ms e situação; filtros extras entram como `children`) e `TabelaPaginada` em modo servidor (`totalItens`, `aoMudarPagina`, `aoMudarTamanho`).

```tsx
const { filtros, atualizar } = useFiltrosUrl(["turma_id"]);
const { data } = useListagem<Aluno>("/api/v1/alunos", filtros);

<BarraFiltros filtros={filtros} aoMudar={atualizar} placeholder="Buscar por nome, e-mail ou matrícula">
  {/* filtro de turma: atualizar({ extras: { turma_id: valor } }) */}
</BarraFiltros>
<TabelaPaginada
  itens={data?.itens ?? []} totalItens={data?.total ?? 0}
  pagina={filtros.pagina} itensPorPagina={filtros.tamanho}
  aoMudarPagina={(pagina) => atualizar({ pagina })}
  aoMudarTamanho={(tamanho) => atualizar({ tamanho })}
  colunas={colunas} obterChave={(aluno) => String(aluno.id)}
/>
```

## [2.8] Agendar publicação

- **Modelo ([2.3]):** `class Publicacao(AgendavelMixin, ModeloBase)` acrescenta `publicar_em` (`timestamptz`); o modelo também precisa de uma coluna booleana `visivel`. Se a tabela já existe: `adicionar_publicar_em(op, "publicacoes")` na migration (`app/agendamento_migracao.py`).
- **Entrada:** `class AvisoEntrada(AgendamentoEntrada)` ganha `publicar_em` (ausente ou nulo = "Publicar agora"). Exige fuso horário no texto e recusa data no passado (422).
- **Saída:** `class AvisoSaida(AgendamentoSaida)` ganha `visivel`, `publicar_em` (UTC, com "Z") e `status` (`oculto` | `agendado` | `publicado`).
- **Painel do aluno ([3.2], [3.4], [3.5]):** use **só** `select(Publicacao).where(filtro_visivel_para_aluno(Publicacao), ...)`. Em consulta por id, aplique o filtro; se nada voltar, responda como inexistente.
- **Sem tarefa agendada:** o conteúdo "aparece sozinho" porque a comparação com `now()` é refeita a cada consulta. No PostgreSQL o `now()` é fixo dentro de uma transação; como cada requisição abre a sua, ele é sempre o atual.
- **Front:** `SeletorPublicacao` ("Publicar agora" / "Agendar para", horário de Brasília), `esquemaAgendamento` (Zod), `valorParaApi(valor)` (null ou ISO em UTC) e `SeloPublicacao` ("Agendado para 25/12 às 09:30"). A conversão não depende do fuso do computador.
- **Windows:** o Python precisa do pacote `tzdata` para achar o fuso de Brasília (já está no `pyproject.toml`).
