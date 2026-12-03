import { consultarApi } from "@/lib/api/cliente";

type CamposComuns = { titulo: string; topico_id: number | null };
export type DadosPublicacao = CamposComuns &
  ({ tipo: "aviso"; conteudo: string } | { tipo: "link"; descricao: string; url: string });

export type Publicacao = CamposComuns & {
  id: number;
  materia_id: number;
  tipo: "aviso" | "link" | "arquivo" | "video";
  descricao: string | null;
  conteudo: string | null;
  url: string | null;
  visivel: boolean;
  publicar_em: string | null;
  ordem: number;
  criado_por: number;
  criado_em: string;
  atualizado_em: string;
};

const caminho = "/api/v1/professor/publicacoes";

export const apiPublicacoes = {
  listar: () => consultarApi<Publicacao[]>(caminho),
  criar: (dados: DadosPublicacao) => consultarApi<Publicacao>(caminho, "POST", dados),
  editar: (id: number, dados: DadosPublicacao) =>
    consultarApi<Publicacao>(`${caminho}/${id}`, "PUT", dados),
};
