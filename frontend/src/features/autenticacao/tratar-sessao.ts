import { ErroApi } from "@/lib/api/cliente";
import { irPara } from "@/lib/navegacao";

/**
 * Chamado pelo TanStack Query quando QUALQUER consulta ou envio falha: se a API
 * disse que a sessão expirou, volta ao login com o aviso. Navegação completa
 * (não `router.push`) para descartar o estado em memória da sessão antiga.
 */
export function tratarErroDeSessao(erro: unknown) {
  if (
    erro instanceof ErroApi &&
    erro.codigo === "sessao_expirada" &&
    window.location.pathname !== "/login"
  ) {
    irPara("/login?aviso=sessao-expirada");
  }
}
