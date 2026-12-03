"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useId, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { consultarApi, ErroApi } from "@/lib/api/cliente";
import { DataPublicacao, TipoPublicacao } from "./metadados-publicacao";

type Resultado = {
  id: number;
  materia_id: number;
  materia_nome: string;
  topico_titulo: string | null;
  titulo: string;
  descricao: string;
  tipo: string;
  publicada_em: string;
};
type Resultados = { itens: Resultado[]; total: number; pagina: number; tamanho: number };

function normalizar(texto: string) {
  return texto.normalize("NFD").replace(/\p{M}/gu, "").toLocaleLowerCase("pt-BR");
}

function Destaque({ texto, termo }: { texto: string; termo: string }) {
  const segmentos = Array.from(new Intl.Segmenter("pt-BR").segment(texto));
  const busca = normalizar(termo);
  if (!busca) return texto;
  const posicoes: number[] = [];
  const normalizado = segmentos
    .map(({ segment }, indice) => {
      const parte = normalizar(segment);
      posicoes.push(...Array.from({ length: parte.length }, () => indice));
      return parte;
    })
    .join("");
  const partes = [];
  let anterior = 0;
  let ocorrencia = normalizado.indexOf(busca);
  while (ocorrencia !== -1) {
    const inicio = segmentos[posicoes[ocorrencia]].index;
    const fim = segmentos[posicoes[ocorrencia + busca.length - 1] + 1]?.index ?? texto.length;
    if (inicio >= anterior) {
      partes.push(
        texto.slice(anterior, inicio),
        <mark key={inicio}>{texto.slice(inicio, fim)}</mark>,
      );
      anterior = fim;
    }
    ocorrencia = normalizado.indexOf(busca, ocorrencia + busca.length);
  }
  return (
    <>
      {partes}
      {texto.slice(anterior)}
    </>
  );
}

export function BuscaConteudo({ materiaId }: { materiaId?: string }) {
  const campo = useId();
  const [entrada, atualizarEntrada] = useState("");
  const [termo, atualizarTermo] = useState("");
  const [pagina, atualizarPagina] = useState(1);
  const texto = entrada.trim();
  useEffect(() => {
    const timer = window.setTimeout(() => {
      atualizarTermo(texto);
      atualizarPagina(1);
    }, 300);
    return () => window.clearTimeout(timer);
  }, [texto]);

  const pronta = texto === termo && Array.from(termo).length >= 2;
  const consulta = useQuery({
    queryKey: ["busca-conteudo", materiaId, termo, pagina],
    queryFn: () => {
      const parametros = new URLSearchParams({ q: termo, pagina: String(pagina) });
      if (materiaId) parametros.set("materia_id", materiaId);
      return consultarApi<Resultados>(`/api/v1/aluno/busca?${parametros}`);
    },
    enabled: pronta,
    retry: false,
    gcTime: 0,
  });
  const dados = consulta.data;

  return (
    <section className="space-y-3" aria-label="Busca de conteúdo">
      <label htmlFor={campo} className="font-semibold">
        {materiaId ? "Buscar nesta matéria" : "Buscar em minhas matérias"}
      </label>
      <Input
        id={campo}
        type="search"
        value={entrada}
        onChange={(evento) => atualizarEntrada(evento.target.value)}
        maxLength={100}
        placeholder="Título ou descrição"
      />
      {texto && Array.from(texto).length < 2 && <p>Digite pelo menos dois caracteres.</p>}
      {pronta && consulta.isFetching && <p role="status">Buscando conteúdo…</p>}
      {pronta && consulta.error && (
        <p role="alert">
          {consulta.error.message}{" "}
          {consulta.error instanceof ErroApi && consulta.error.status === 401 && (
            <Link href="/login">Entrar</Link>
          )}
        </p>
      )}
      {pronta && dados && (
        <>
          {dados.total === 0 && <p role="status">Nenhum conteúdo encontrado.</p>}
          <ul className="space-y-2">
            {dados.itens.map((item) => (
              <li key={item.id} className="rounded border p-3">
                <Link
                  className="font-semibold underline"
                  href={`/aluno/materias/${item.materia_id}#publicacao-${item.id}`}
                >
                  <Destaque texto={item.titulo} termo={termo} />
                </Link>
                <p>
                  <Destaque texto={item.descricao} termo={termo} />
                </p>
                <p className="text-sm">
                  {item.materia_nome} · {item.topico_titulo ?? "Geral"} ·{" "}
                  <TipoPublicacao tipo={item.tipo} /> · <DataPublicacao data={item.publicada_em} />
                </p>
              </li>
            ))}
          </ul>
          {(dados.total > dados.tamanho || pagina > 1) && (
            <nav aria-label="Páginas da busca" className="flex items-center gap-3">
              <Button
                variant="outline"
                disabled={pagina === 1}
                onClick={() => atualizarPagina(pagina - 1)}
              >
                Anterior
              </Button>
              <span>Página {pagina}</span>
              <Button
                variant="outline"
                disabled={pagina * dados.tamanho >= dados.total}
                onClick={() => atualizarPagina(pagina + 1)}
              >
                Próxima
              </Button>
            </nav>
          )}
        </>
      )}
    </section>
  );
}
