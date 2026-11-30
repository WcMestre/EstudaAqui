import { enviarParaApi, requisitarApi } from "@/lib/api/cliente";

import type { Papel } from "./areas";

export type UsuarioLogado = { id: number; nome: string; email: string; papel: Papel };

export function entrar(dados: { email: string; senha: string }) {
  return enviarParaApi<UsuarioLogado>("/api/v1/auth/login", dados);
}

export function sair() {
  return requisitarApi<void>("/api/v1/auth/logout", { metodo: "POST" });
}

export function buscarUsuarioAtual() {
  return requisitarApi<UsuarioLogado>("/api/v1/auth/eu");
}
