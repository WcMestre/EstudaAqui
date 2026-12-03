import { urlHttpExterna } from "@/features/publicacoes/conteudo";

// A #18 valida e salva o vídeo de origem. A #24 extrai só o identificador
// e monta o iframe em um domínio conhecido, sem reutilizar HTML ou src livres.
export function enderecoVideoExterno(valor: string): string | undefined {
  const url = urlHttpExterna(valor);
  if (!url || url.port) return;

  if (["youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"].includes(url.hostname)) {
    const id =
      url.hostname === "youtu.be"
        ? url.pathname.slice(1)
        : url.pathname === "/watch"
          ? url.searchParams.get("v")
          : /^\/(?:shorts|embed)\/([^/]+)$/.exec(url.pathname)?.[1];
    if (id && /^[a-z0-9_-]{11}$/i.test(id)) return `https://www.youtube-nocookie.com/embed/${id}`;
  }
  if (["vimeo.com", "www.vimeo.com", "player.vimeo.com"].includes(url.hostname)) {
    const id = /^\/(?:video\/)?(\d+)\/?$/.exec(url.pathname)?.[1];
    if (id) return `https://player.vimeo.com/video/${id}`;
  }
}
