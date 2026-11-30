"use client";

import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { EstadoVazio } from "@/components/ui/estado-vazio";

export type ColunaTabela<T> = {
  cabecalho: string;
  render: (item: T) => ReactNode;
};

export function TabelaPaginada<T>({
  itens,
  colunas,
  obterChave,
  pagina,
  itensPorPagina = 5,
  aoMudarPagina,
  vazioTitulo = "Nenhum registro encontrado",
  vazioDescricao = "Não há itens para exibir no momento.",
}: {
  itens: T[];
  colunas: ColunaTabela<T>[];
  obterChave: (item: T, indice: number) => string;
  pagina: number;
  itensPorPagina?: number;
  aoMudarPagina: (novaPagina: number) => void;
  vazioTitulo?: string;
  vazioDescricao?: string;
}) {
  if (itens.length === 0) {
    return <EstadoVazio titulo={vazioTitulo} descricao={vazioDescricao} />;
  }

  const totalPaginas = Math.max(1, Math.ceil(itens.length / itensPorPagina));
  const paginaSegura = Math.min(Math.max(1, pagina), totalPaginas);
  const inicio = (paginaSegura - 1) * itensPorPagina;
  const itensDaPagina = itens.slice(inicio, inicio + itensPorPagina);

  return (
    <div className="grid gap-3">
      <div className="w-full overflow-x-auto rounded-md border">
        <table className="w-full border-collapse text-left text-sm">
          <thead className="border-b bg-muted/50">
            <tr>
              {colunas.map((coluna) => (
                <th key={coluna.cabecalho} className="px-4 py-2.5 font-medium">
                  {coluna.cabecalho}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {itensDaPagina.map((item, idx) => (
              <tr key={obterChave(item, inicio + idx)} className="border-b last:border-b-0">
                {colunas.map((coluna) => (
                  <td key={coluna.cabecalho} className="px-4 py-2.5">
                    {coluna.render(item)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between gap-2 text-sm text-muted-foreground">
        <span>
          Página {paginaSegura} de {totalPaginas}
        </span>
        <div className="flex gap-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={paginaSegura <= 1}
            onClick={() => aoMudarPagina(paginaSegura - 1)}
          >
            Anterior
          </Button>
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={paginaSegura >= totalPaginas}
            onClick={() => aoMudarPagina(paginaSegura + 1)}
          >
            Próxima
          </Button>
        </div>
      </div>
    </div>
  );
}
