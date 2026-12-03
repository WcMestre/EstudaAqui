"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { consultarApi, ErroApi } from "@/lib/api/cliente";

type Publicacao = {
  id: number;
  tipo: string;
  titulo: string;
  descricao: string;
  publicada_em: string;
};
type ConteudoMateria = {
  materia: { id: number; nome: string; descricao: string };
  topicos: { titulo: string; publicacoes: Publicacao[] }[];
};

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

export function PainelMateria({ materiaId }: { materiaId: string }) {
  const conteudo = useQuery({
    queryKey: ["conteudo-materia", materiaId],
    queryFn: () => consultarApi<ConteudoMateria>(`/api/v1/aluno/materias/${materiaId}/conteudo`),
    retry: false,
  });
  if (conteudo.isPending) return <p>Carregando matéria…</p>;
  if (conteudo.error)
    return (
      <p role="alert">
        {conteudo.error.message}{" "}
        {conteudo.error instanceof ErroApi && conteudo.error.status === 401 && (
          <Link href="/login">Entrar</Link>
        )}
      </p>
    );
  const { materia, topicos } = conteudo.data;

  return (
    <section className="space-y-4">
      <h1 className="text-3xl font-bold">{materia.nome}</h1>
      {materia.descricao && <p>{materia.descricao}</p>}
      {topicos.length === 0 && <p>Nenhum conteúdo disponível.</p>}
      {topicos.map((topico, indice) => (
        <details key={`${indice}-${topico.titulo}`} open className="rounded-lg border p-4">
          <summary className="cursor-pointer font-semibold">{topico.titulo}</summary>
          {topico.publicacoes.length === 0 && (
            <p className="mt-3">Nenhuma publicação neste tópico.</p>
          )}
          {topico.publicacoes.map((publicacao) => (
            <article
              id={`publicacao-${publicacao.id}`}
              key={publicacao.id}
              className="my-3 scroll-mt-4 rounded border p-3 target:ring-2"
            >
              <div className="flex flex-wrap justify-between gap-2 text-sm">
                <TipoPublicacao tipo={publicacao.tipo} />
                <DataPublicacao data={publicacao.publicada_em} />
              </div>
              <h2 className="font-semibold">{publicacao.titulo}</h2>
              <p>{publicacao.descricao}</p>
            </article>
          ))}
        </details>
      ))}
    </section>
  );
}
