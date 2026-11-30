import { NextResponse, type NextRequest } from "next/server";

import { decidirAcesso } from "@/features/autenticacao/acesso";
import { COOKIE_SESSAO } from "@/features/autenticacao/constantes";

/**
 * Primeira barreira das telas protegidas (issue [1.1]). No Next 16 o antigo
 * `middleware.ts` se chama `proxy.ts`. A API continua sendo quem protege os dados.
 *
 * Atenção: o cookie é criado pela API; o proxy só o enxerga se ele for enviado
 * também ao domínio do front (localhost em desenvolvimento; em produção, o
 * cookie precisa valer para os dois endereços).
 */
export function proxy(requisicao: NextRequest) {
  const decisao = decidirAcesso(
    requisicao.nextUrl.pathname,
    requisicao.cookies.get(COOKIE_SESSAO)?.value,
  );

  if (decisao.tipo === "ir-para-login") {
    const destino = new URL("/login", requisicao.url);
    if (decisao.aviso) destino.searchParams.set("aviso", decisao.aviso);
    if (decisao.proximo) destino.searchParams.set("proximo", decisao.proximo);
    const resposta = NextResponse.redirect(destino);
    if (decisao.apagarCookie) resposta.cookies.delete(COOKIE_SESSAO);
    return resposta;
  }

  const resposta = NextResponse.next();
  if (decisao.protegida) {
    // Tela protegida não fica em cache: depois de "Sair", o botão "voltar" não a reabre.
    resposta.headers.set("Cache-Control", "no-store");
  }
  return resposta;
}

// Tudo passa pelo proxy, menos arquivos do Next e arquivos com extensão (imagens etc.).
export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};
