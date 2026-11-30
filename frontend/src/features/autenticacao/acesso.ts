import { tokenExpirado } from "./jwt";

/** Telas que qualquer pessoa abre sem entrar. Todo o resto exige sessão. */
export const ROTAS_PUBLICAS = [
  "/",
  "/login",
  "/esqueci-senha",
  "/redefinir-senha",
  "/acesso-negado",
] as const;

export type DecisaoDeAcesso =
  | { tipo: "liberar"; protegida: boolean }
  | { tipo: "ir-para-login"; proximo?: string; aviso?: "sessao-expirada"; apagarCookie?: boolean };

/**
 * Regra do proxy: sem cookie vai para o login (guardando para onde queria ir);
 * com cookie vencido vai para o login com o aviso de sessão expirada.
 * É só a primeira barreira, para a pessoa não ver a tela vazia: quem protege
 * os dados de verdade é a API, que confere a sessão em toda requisição.
 */
export function decidirAcesso(
  caminho: string,
  token: string | undefined,
  agoraMs: number = Date.now(),
): DecisaoDeAcesso {
  if ((ROTAS_PUBLICAS as readonly string[]).includes(caminho)) {
    return { tipo: "liberar", protegida: false };
  }
  if (!token) return { tipo: "ir-para-login", proximo: caminho };
  if (tokenExpirado(token, agoraMs)) {
    return { tipo: "ir-para-login", aviso: "sessao-expirada", apagarCookie: true };
  }
  return { tipo: "liberar", protegida: true };
}
