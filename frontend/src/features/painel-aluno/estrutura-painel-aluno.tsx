import type { ReactNode } from "react";

import { type DestinoAluno, NavegacaoAluno } from "./navegacao-aluno";

type Props = {
  destinos: readonly DestinoAluno[];
  caminhoAtual: string;
  children: ReactNode;
};

// Montar dentro do layout autenticado do aluno. Usar a mesma estrutura em
// todas as telas evita que cada issue escolha largura e navegação diferentes.
// min-w-0 mantém os cartões e players dentro da coluna quando o texto é longo.
export function EstruturaPainelAluno({ destinos, caminhoAtual, children }: Props) {
  return (
    <div className="mx-auto grid w-full max-w-7xl gap-4 px-4 py-4 md:grid-cols-[12rem_minmax(0,1fr)] md:items-start md:gap-6 md:px-6">
      <NavegacaoAluno destinos={destinos} caminhoAtual={caminhoAtual} />
      <main className="min-w-0 space-y-4 [overflow-wrap:anywhere]">{children}</main>
    </div>
  );
}
