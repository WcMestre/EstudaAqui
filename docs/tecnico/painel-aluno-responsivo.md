# Painel do aluno em telas pequenas

## Conexão da issue #28

`EstruturaPainelAluno` organiza navegação e conteúdo em uma coluna no celular e duas a partir de `md`. `NavegacaoAluno` oferece um botão de menu no celular, mantém o menu visível em telas maiores, indica a página atual e devolve o foco ao fechar com Escape. Links de navegação, visualização e download usam alvos de pelo menos 44 px. Vídeos e imagens da #24 respeitam a largura disponível. O navegador adapta a visualização do PDF aberto em nova aba.

A [#22](https://github.com/WcMestre/EstudaAqui/issues/22) deve montar a estrutura dentro do layout protegido do aluno. O componente contém o marco `main`; substitua o contêiner anterior que desempenhava essa função. Passe apenas links de telas disponíveis no layout e o caminho atual. O grupo aplica a mesma estrutura às páginas da [#23](https://github.com/WcMestre/EstudaAqui/issues/23), [#25](https://github.com/WcMestre/EstudaAqui/issues/25) e [#26](https://github.com/WcMestre/EstudaAqui/issues/26). A autorização continua no layout e no servidor.

```tsx
<EstruturaPainelAluno
  destinos={[
    { caminho: "/aluno", rotulo: "Minhas matérias" },
    { caminho: "/aluno/materias/3", rotulo: "História" },
  ]}
  caminhoAtual="/aluno/materias/3"
>
  <PainelDaMateria />
</EstruturaPainelAluno>
```

## Testes

O Vitest comprova o estado expandido, a página ativa, o fechamento por Escape, o retorno do foco e o marco principal. Execute `npm test -- src/features/painel-aluno src/features/materiais`.

Quando as telas estiverem conectadas, testar com aluno autenticado no Chrome DevTools e no Playwright em **360, 768 e 1280 px**. Nas páginas de matérias, conteúdo, busca e novidades, verificar:

1. A largura de rolagem da página deve ser menor ou igual à largura da janela. Repetir com título comprido, várias publicações e nome de arquivo longo.
2. Em 360 px, verificar menu recolhido, ativação por teclado, fechamento com Escape e tamanho de pelo menos 44 por 44 px das ações.
3. Em 768 e 1280 px, verificar navegação visível e mídia dentro da coluna. Em todos os tamanhos, reproduzir um vídeo, abrir um PDF e baixar um anexo.
4. Rodar Lighthouse na área autenticada, usando a meta de **90 em Acessibilidade**, e verificar leitura e contraste sem zoom.

Os testes unitários cobrem comportamento e marcação. A ausência de rolagem horizontal, as medidas dos alvos e a auditoria Lighthouse precisam das telas montadas no navegador.
