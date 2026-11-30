/** Contrato padronizado das listagens do administrador (issue [1.9]). Espelha backend/app/listagem.py. */

export type Situacao = "ativos" | "inativos" | "todos";

export type Pagina<T> = { itens: T[]; total: number; pagina: number; tamanho: number };

export type Filtros = {
  busca: string;
  ativo: Situacao;
  pagina: number;
  tamanho: number;
  /** Filtros próprios de cada listagem (ex.: { turma_id: "3" } em alunos). */
  extras: Record<string, string>;
};

export const TAMANHO_PADRAO = 20;
export const TAMANHO_MAXIMO = 100;
export const TAMANHOS_DISPONIVEIS = [10, 20, 50, 100] as const;
export const SITUACOES: { valor: Situacao; rotulo: string }[] = [
  { valor: "ativos", rotulo: "Ativos" },
  { valor: "inativos", rotulo: "Inativos" },
  { valor: "todos", rotulo: "Todos" },
];

type Leitor = { get(chave: string): string | null };

function inteiroPositivo(valor: string | null, padrao: number): number {
  const numero = Number(valor);
  return Number.isInteger(numero) && numero >= 1 ? numero : padrao;
}

/** Lê os filtros da URL; qualquer valor inválido vira o padrão. */
export function lerFiltros(params: Leitor, chavesExtras: readonly string[] = []): Filtros {
  const ativo = params.get("ativo");
  const extras: Record<string, string> = {};
  for (const chave of chavesExtras) {
    const valor = params.get(chave);
    if (valor) extras[chave] = valor;
  }
  return {
    busca: params.get("busca") ?? "",
    ativo: ativo === "inativos" || ativo === "todos" ? ativo : "ativos",
    pagina: inteiroPositivo(params.get("pagina"), 1),
    tamanho: Math.min(inteiroPositivo(params.get("tamanho"), TAMANHO_PADRAO), TAMANHO_MAXIMO),
    extras,
  };
}

/**
 * Monta a query string. Os valores padrão ficam de fora para a URL ficar limpa
 * (ativo=ativos e pagina=1 não aparecem); a chamada à API os inclui.
 */
export function montarQueryString(filtros: Filtros, { incluirPadroes = false } = {}): string {
  const consulta = new URLSearchParams();
  const busca = filtros.busca.trim();
  if (busca) consulta.set("busca", busca);
  if (incluirPadroes || filtros.ativo !== "ativos") consulta.set("ativo", filtros.ativo);
  if (incluirPadroes || filtros.pagina !== 1) consulta.set("pagina", String(filtros.pagina));
  if (incluirPadroes || filtros.tamanho !== TAMANHO_PADRAO) {
    consulta.set("tamanho", String(filtros.tamanho));
  }
  for (const [chave, valor] of Object.entries(filtros.extras)) {
    if (valor) consulta.set(chave, valor);
  }
  return consulta.toString();
}

export type MudancaDeFiltro = Partial<Omit<Filtros, "extras">> & {
  extras?: Record<string, string>;
};

/** Mudar busca, situação, tamanho ou filtros extras volta para a página 1. */
export function aplicarMudanca(atual: Filtros, mudanca: MudancaDeFiltro): Filtros {
  return {
    ...atual,
    ...mudanca,
    extras: { ...atual.extras, ...mudanca.extras },
    pagina: mudanca.pagina ?? 1,
  };
}
