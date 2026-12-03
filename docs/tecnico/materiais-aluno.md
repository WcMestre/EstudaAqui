# Visualização e download de materiais

## Integração da issue #24

1. A [#23](https://github.com/WcMestre/EstudaAqui/issues/23) monta `MaterialPublicado` dentro de cada cartão, usando as publicações já filtradas para o aluno. Adaptar os campos por tipo, passando para arquivos e vídeos apenas `{id, nome_original, mime}` para cada anexo. Os tipos aviso e link usam o visualizador seguro da #16.
2. Montar `criar_rota_arquivo_aluno(exigir_papel("aluno"), consultar_arquivo, raiz_privada)`. A função de consulta tem assinatura `(sessao, aluno_id, arquivo_id) -> ArquivoAutorizado | None`. O `aluno_id` chega da sessão, nunca da URL. A raiz é a configuração de armazenamento privado usada pela [#17](https://github.com/WcMestre/EstudaAqui/issues/17). Reaproveitar a configuração sob responsabilidade dessa issue.
3. Na consulta, unir arquivo, publicação, turmas destinatárias e matrículas do aluno. Reutilizar o filtro da #23 que inclui visibilidade e agenda. Retornar `None` para qualquer arquivo sem acesso, inexistente, oculto ou ainda agendado. Retornar `ArquivoAutorizado(nome_original, nome_armazenado, mime)` só depois de aplicar toda a regra. A decisão fica no servidor.
4. Para a [#18](https://github.com/WcMestre/EstudaAqui/issues/18), vídeos hospedados usam o mesmo endpoint de arquivos. Links públicos de YouTube e Vimeo são convertidos em embeds de provedores conhecidos. A [#17](https://github.com/WcMestre/EstudaAqui/issues/17) pode usar `responder_arquivo` na entrega para o professor após a consulta própria confirmar o vínculo com a matéria.

## Contrato e exemplos

- `GET /api/v1/aluno/arquivos/4` abre PDF, imagem ou vídeo compatível em modo inline. Outros tipos recebem anexo. `?baixar=1` força anexo com o nome original. O navegador abre o PDF em uma nova aba.
- O endpoint aplica a autorização também a pedidos parciais de vídeo. `Range: bytes=0-1023` pode retornar `206` e `Content-Range`. As respostas de conteúdo têm `X-Content-Type-Options: nosniff` e `Cache-Control: private, no-store`.
- A API nunca devolve `nome_armazenado` para o navegador. O servidor abre apenas arquivos regulares diretamente dentro da raiz configurada. Um arquivo autorizado no banco, mas ausente no armazenamento, também retorna `404`.

```json
{"tipo":"arquivo","titulo":"Leitura da semana","arquivos":[{"id":4,"nome_original":"Capítulo 1.pdf","mime":"application/pdf"}]}
```

## Testes para quem integrar

Executar `uv run pytest tests/unitarios/test_materiais.py` e `npm test -- src/features/materiais`. A suíte isolada usa um arquivo temporário e uma consulta simulada para verificar disposição, intervalo de bytes, autorização antes da leitura e armazenamento. Os componentes são testados com dados em memória.

Para a [#27](https://github.com/WcMestre/EstudaAqui/issues/27), reutilizar a mesma URL em dois alunos de turmas diferentes. Esperar `200` ou `206` para o autorizado e `404` para outro aluno, publicação oculta, publicação agendada e arquivo inexistente. Esperar `401` sem sessão e `403` para perfil indevido. Repetir com `?baixar=1` e com `Range`. Confirmar no navegador reprodução dentro da página, visualização em PDF e download com acentos no nome original.
