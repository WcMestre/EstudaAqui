import { consultarApi } from "@/lib/api/cliente";

/** Contrato de GET /api/v1/professor/materia (ver docs/tecnico/painel-professor.md). */
export type TurmaDoPainel = { id: number; nome: string; periodo: string; total_alunos: number };
export type ConteudoDoPainel = { id: number; tipo: string; titulo: string; criado_em: string };
export type PainelMateria = {
  id: number;
  nome: string;
  descricao: string;
  ativo: boolean;
  professor: { id: number; nome: string };
  turmas: TurmaDoPainel[];
  conteudos: ConteudoDoPainel[];
};

export const CHAVE_PAINEL_PROFESSOR = ["professor", "materia"] as const;

/** A matéria vem da sessão: a rota não recebe id nenhum. */
export function buscarMinhaMateria() {
  return consultarApi<PainelMateria>("/api/v1/professor/materia");
}
