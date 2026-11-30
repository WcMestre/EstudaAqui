/**
 * Navegação COMPLETA (recarrega a página), em vez de `router.push`.
 * Usada ao entrar/sair da sessão para descartar o estado em memória e o cache das
 * telas protegidas. Fica isolada aqui para os testes poderem trocá-la.
 */
export function irPara(caminho: string): void {
  window.location.assign(caminho);
}
