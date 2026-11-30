/** "Nenhum resultado", "1 resultado", "2.500 resultados". */
export function textoTotal(total: number): string {
  if (total === 0) return "Nenhum resultado";
  return total === 1 ? "1 resultado" : `${total.toLocaleString("pt-BR")} resultados`;
}
