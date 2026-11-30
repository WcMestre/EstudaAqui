"use client";

import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { requisitarApi } from "@/lib/api/cliente";

import { montarQueryString, type Filtros, type Pagina } from "./parametros";

/**
 * Busca uma listagem paginada do administrador:
 *   const { data, isFetching } = useListagem<Aluno>("/api/v1/alunos", filtros);
 * Enquanto a nova página carrega, mantém a anterior na tela (sem piscar).
 */
export function useListagem<T>(caminho: string, filtros: Filtros) {
  return useQuery({
    queryKey: ["listagem", caminho, filtros],
    queryFn: () =>
      requisitarApi<Pagina<T>>(
        `${caminho}?${montarQueryString(filtros, { incluirPadroes: true })}`,
      ),
    placeholderData: keepPreviousData,
  });
}
