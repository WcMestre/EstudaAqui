"use client";

import { useQuery } from "@tanstack/react-query";

import { buscarUsuarioAtual } from "./api";
import { CHAVE_USUARIO_ATUAL } from "./constantes";

/**
 * Quem está logado, disponível em qualquer tela:
 *   const { usuario, carregando } = useUsuarioAtual();
 * `usuario` é null para quem não entrou (ou cuja sessão expirou).
 */
export function useUsuarioAtual() {
  const consulta = useQuery({
    queryKey: CHAVE_USUARIO_ATUAL,
    queryFn: buscarUsuarioAtual,
    retry: false,
    staleTime: 60_000,
  });
  return { usuario: consulta.data ?? null, carregando: consulta.isPending };
}
