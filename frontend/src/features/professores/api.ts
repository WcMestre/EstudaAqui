import { consultarApi } from "@/lib/api/cliente";

export type Professor = { id: number; nome: string; email: string; ativo: boolean };
export type PaginaProfessores = {
  itens: Professor[];
  total: number;
  pagina: number;
  tamanho: number;
};
export type DadosProfessor = { nome: string; email: string };
export type NovoProfessor = DadosProfessor & { senha_provisoria: string };

const caminho = "/api/v1/admin/professores";

// A #13 pode acrescentar busca sem mudar o formato da listagem. A #9 pode
// consultar ativos e aplicar no servidor o vínculo exclusivo com a matéria.
export const apiProfessores = {
  listar: (pagina: number) => consultarApi<PaginaProfessores>(`${caminho}?pagina=${pagina}`),
  criar: (dados: NovoProfessor) => consultarApi<Professor>(caminho, "POST", dados),
  editar: (id: number, dados: DadosProfessor) =>
    consultarApi<Professor>(`${caminho}/${id}`, "PUT", dados),
  alterarSituacao: (id: number, ativo: boolean) =>
    consultarApi<Professor>(`${caminho}/${id}/ativo`, "PATCH", { ativo }),
};
