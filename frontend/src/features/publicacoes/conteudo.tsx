"use client";

import DOMPurify from "dompurify";
import { useSyncExternalStore } from "react";

// Usado também pelo player da #24. O servidor valida o endereço ao gravar,
// mas o consumidor ainda pode receber registros antigos ou de outra origem.
export function urlHttpExterna(valor: string): URL | undefined {
  if (!/^https?:\/\//i.test(valor)) return;
  try {
    const url = new URL(valor);
    if (["http:", "https:"].includes(url.protocol) && !url.username && !url.password) return url;
  } catch {
    return;
  }
}

const inscrever = () => () => {};
const cliente = () => true;
const servidor = () => false;

export function ConteudoFormatado({ html }: { html: string }) {
  // Renderizar o mesmo estado vazio durante o SSR e a hidratação. O DOMPurify
  // usa o DOM do navegador para reaplicar a lista de permissões do servidor.
  const podeSanitizar = useSyncExternalStore(inscrever, cliente, servidor);
  if (!podeSanitizar) return null;

  const seguro = DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ["p", "br", "strong", "b", "em", "i", "s", "ul", "ol", "li", "h2", "h3", "a"],
    ALLOWED_ATTR: ["href", "rel"],
    ALLOW_ARIA_ATTR: false,
    ALLOW_DATA_ATTR: false,
    ALLOWED_URI_REGEXP: /^https?:\/\//i,
  });
  return (
    <div
      className="min-w-0 break-words [&_a]:underline [&_h2]:text-xl [&_h3]:text-lg [&_ol]:list-decimal [&_ol]:pl-6 [&_ul]:list-disc [&_ul]:pl-6"
      dangerouslySetInnerHTML={{ __html: seguro }}
    />
  );
}

export function LinkExterno({ url, titulo }: { url: string; titulo: string }) {
  const destino = urlHttpExterna(url);
  if (!destino) return <p>Link indisponível.</p>;
  return (
    <a
      className="inline-flex min-h-11 min-w-11 items-center underline break-words"
      href={destino.href}
      target="_blank"
      rel="noopener noreferrer"
    >
      {titulo}
    </a>
  );
}
