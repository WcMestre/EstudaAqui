import { ConteudoFormatado, LinkExterno } from "@/features/publicacoes/conteudo";

import { type ArquivoMaterial, enderecoArquivo } from "./api";
import { enderecoVideoExterno } from "./video-externo";

type Material =
  | { tipo: "aviso"; titulo: string; conteudo: string }
  | { tipo: "link"; titulo: string; url: string }
  | { tipo: "arquivo"; titulo: string; arquivos: readonly ArquivoMaterial[] }
  | { tipo: "video"; titulo: string; url: string | null; arquivos: readonly ArquivoMaterial[] };

// Recebe somente publicações da consulta autorizada da #23. O componente
// não decide quem pode abrir um material. Até um pedido direto de imagem,
// PDF ou vídeo passa pelo endpoint que reavalia as regras de acesso.
export function MaterialPublicado({ material }: { material: Material }) {
  return (
    <section className="grid min-w-0 gap-4 [overflow-wrap:anywhere]">
      <h3 className="font-semibold">{material.titulo}</h3>
      {material.tipo === "aviso" && <ConteudoFormatado html={material.conteudo} />}
      {material.tipo === "link" && <LinkExterno url={material.url} titulo={material.titulo} />}
      {material.tipo === "video" && material.url && (
        <VideoExterno titulo={material.titulo} url={material.url} />
      )}
      {(material.tipo === "arquivo" || material.tipo === "video") && (
        <ul className="grid min-w-0 gap-4">
          {material.arquivos.map((arquivo) => (
            <li key={arquivo.id}>
              <Arquivo arquivo={arquivo} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

const estiloAcao =
  "inline-flex min-h-11 min-w-11 max-w-full items-center underline [overflow-wrap:anywhere]";
const tiposImagem = new Set(["image/avif", "image/gif", "image/jpeg", "image/png", "image/webp"]);

function Arquivo({ arquivo }: { arquivo: ArquivoMaterial }) {
  const endereco = enderecoArquivo(arquivo.id);
  const mime = arquivo.mime.toLowerCase();

  return (
    <div className="grid min-w-0 gap-2">
      {tiposImagem.has(mime) && (
        // O navegador envia a sessão diretamente para a API. Um otimizador
        // que buscasse a imagem no servidor perderia essas credenciais.
        // eslint-disable-next-line @next/next/no-img-element
        <img
          src={endereco}
          alt={arquivo.nome_original}
          loading="lazy"
          className="h-auto max-w-full rounded-md"
        />
      )}
      {["video/mp4", "video/webm"].includes(mime) && (
        <video
          src={endereco}
          controls
          playsInline
          preload="metadata"
          aria-label={arquivo.nome_original}
          className="h-auto w-full max-w-full rounded-md"
        >
          Use o link abaixo se o navegador não puder reproduzir o vídeo.
        </video>
      )}
      <div className="flex flex-wrap gap-x-4">
        {mime === "application/pdf" && (
          <a className={estiloAcao} href={endereco} target="_blank" rel="noopener noreferrer">
            Visualizar {arquivo.nome_original}
          </a>
        )}
        <a className={estiloAcao} href={enderecoArquivo(arquivo.id, true)}>
          Baixar {arquivo.nome_original}
        </a>
      </div>
    </div>
  );
}

function VideoExterno({ titulo, url }: { titulo: string; url: string }) {
  const endereco = enderecoVideoExterno(url);
  if (!endereco) return <p>Vídeo indisponível.</p>;
  return (
    <iframe
      src={endereco}
      title={titulo}
      className="aspect-video w-full rounded-md"
      loading="lazy"
      allow="encrypted-media; picture-in-picture; fullscreen"
      allowFullScreen
      referrerPolicy="strict-origin-when-cross-origin"
    />
  );
}
