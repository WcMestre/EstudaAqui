const formatos: Record<string, { icone: string; nome: string }> = {
  aviso: { icone: "📣", nome: "Aviso" },
  texto: { icone: "📄", nome: "Texto" },
  arquivo: { icone: "📎", nome: "Arquivo" },
  video: { icone: "🎬", nome: "Vídeo" },
  link: { icone: "🔗", nome: "Link externo" },
  questionario: { icone: "📝", nome: "Questionário" },
  entrega: { icone: "📥", nome: "Entrega de arquivo" },
};

export function TipoPublicacao({ tipo }: { tipo: string }) {
  const formato = formatos[tipo] ?? { icone: "📄", nome: "Publicação" };
  return (
    <span>
      <span aria-hidden="true">{formato.icone}</span> {formato.nome}
    </span>
  );
}

export function DataPublicacao({ data }: { data: string }) {
  return (
    <time dateTime={data}>
      {new Intl.DateTimeFormat("pt-BR", { timeZone: "America/Sao_Paulo" }).format(new Date(data))}
    </time>
  );
}
