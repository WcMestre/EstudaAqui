/**
 * Nome do cookie de sessão. Precisa ser igual a COOKIE_SESSAO_NOME do back-end
 * (padrão "estudaaqui_sessao"). O cookie é HttpOnly: o navegador o envia, mas o
 * JavaScript da página não consegue lê-lo; só o proxy (servidor do Next) vê.
 */
export const COOKIE_SESSAO = "estudaaqui_sessao";

/** Chave do TanStack Query que guarda "quem está logado". */
export const CHAVE_USUARIO_ATUAL = ["usuario-atual"] as const;
