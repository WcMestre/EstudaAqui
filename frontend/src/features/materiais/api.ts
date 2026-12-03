import { URL_DA_API } from "@/lib/api/cliente";

export type ArquivoMaterial = {
  id: number;
  nome_original: string;
  mime: string;
};

// Todos os tipos usam o mesmo endpoint autenticado. A resposta serve a
// mídia direta no navegador e o arquivo com o nome original ao baixar.
export function enderecoArquivo(id: number, baixar = false): string {
  const caminho = `${URL_DA_API}/api/v1/aluno/arquivos/${id}`;
  return baixar ? `${caminho}?baixar=1` : caminho;
}
