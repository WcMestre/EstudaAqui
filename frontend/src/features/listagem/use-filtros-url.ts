"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useCallback, useMemo } from "react";

import {
  aplicarMudanca,
  lerFiltros,
  montarQueryString,
  type Filtros,
  type MudancaDeFiltro,
} from "./parametros";

/**
 * Filtros da listagem guardados na URL (?busca=...&ativo=...&pagina=...): o botão
 * "voltar" e o link copiado mantêm a busca. `chavesExtras` lista os filtros próprios
 * da tela (ex.: ["turma_id"] em alunos).
 *
 * Como usa `useSearchParams`, a tela que o usa precisa estar dentro de <Suspense>.
 */
export function useFiltrosUrl(chavesExtras: readonly string[] = []) {
  const roteador = useRouter();
  const caminho = usePathname();
  const parametros = useSearchParams();
  const chaves = chavesExtras.join(",");

  const filtros: Filtros = useMemo(
    () => lerFiltros(parametros, chaves ? chaves.split(",") : []),
    [parametros, chaves],
  );

  const atualizar = useCallback(
    (mudanca: MudancaDeFiltro) => {
      const consulta = montarQueryString(aplicarMudanca(filtros, mudanca));
      roteador.replace(consulta ? `${caminho}?${consulta}` : caminho, { scroll: false });
    },
    [filtros, caminho, roteador],
  );

  return { filtros, atualizar };
}
