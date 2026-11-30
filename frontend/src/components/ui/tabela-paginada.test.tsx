import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { TabelaPaginada, type ColunaTabela } from "./tabela-paginada";

type Pessoa = { id: number; nome: string };
const COLUNAS: ColunaTabela<Pessoa>[] = [{ cabecalho: "Nome", render: (p) => p.nome }];
const pessoas = (quantidade: number, desde = 1): Pessoa[] =>
  Array.from({ length: quantidade }, (_, i) => ({ id: desde + i, nome: `Pessoa ${desde + i}` }));
const chave = (p: Pessoa) => String(p.id);

describe("TabelaPaginada — no navegador (modo padrão)", () => {
  it("divide todos os itens em páginas e mostra o total", () => {
    render(
      <TabelaPaginada
        itens={pessoas(12)}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        itensPorPagina={5}
        aoMudarPagina={vi.fn()}
      />,
    );

    expect(screen.getAllByRole("row")).toHaveLength(1 + 5); // cabeçalho + 5
    expect(screen.getByText("12 resultados · Página 1 de 3")).toBeVisible();
  });

  it("sem itens mostra o estado vazio", () => {
    render(
      <TabelaPaginada
        itens={[]}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        aoMudarPagina={vi.fn()}
        vazioTitulo="Nada por aqui"
      />,
    );

    expect(screen.getByText("Nada por aqui")).toBeVisible();
  });

  it("não mostra a escolha de 'Por página' se ninguém pediu", () => {
    render(
      <TabelaPaginada
        itens={pessoas(3)}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        aoMudarPagina={vi.fn()}
      />,
    );

    expect(screen.queryByLabelText("Por página")).not.toBeInTheDocument();
  });
});

describe("TabelaPaginada — no servidor (issue [1.9])", () => {
  it("mostra só os itens recebidos (a API já paginou) e o total geral", () => {
    render(
      <TabelaPaginada
        itens={pessoas(20, 21)} // página 2 de 45 resultados
        colunas={COLUNAS}
        obterChave={chave}
        pagina={2}
        itensPorPagina={20}
        totalItens={45}
        aoMudarPagina={vi.fn()}
      />,
    );

    expect(screen.getAllByRole("row")).toHaveLength(1 + 20);
    expect(screen.getByText("Pessoa 21")).toBeVisible();
    expect(screen.getByText("45 resultados · Página 2 de 3")).toBeVisible();
  });

  it("total zero mostra o estado vazio", () => {
    render(
      <TabelaPaginada
        itens={[]}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        itensPorPagina={20}
        totalItens={0}
        aoMudarPagina={vi.fn()}
        vazioTitulo="Nenhum aluno encontrado"
      />,
    );

    expect(screen.getByText("Nenhum aluno encontrado")).toBeVisible();
  });

  it("Anterior e Próxima respeitam os limites e pedem a página vizinha", async () => {
    const aoMudarPagina = vi.fn();
    const { rerender } = render(
      <TabelaPaginada
        itens={pessoas(20)}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        itensPorPagina={20}
        totalItens={45}
        aoMudarPagina={aoMudarPagina}
      />,
    );
    expect(screen.getByRole("button", { name: "Anterior" })).toBeDisabled();

    await userEvent.click(screen.getByRole("button", { name: "Próxima" }));
    expect(aoMudarPagina).toHaveBeenCalledWith(2);

    rerender(
      <TabelaPaginada
        itens={pessoas(5, 41)}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={3}
        itensPorPagina={20}
        totalItens={45}
        aoMudarPagina={aoMudarPagina}
      />,
    );
    expect(screen.getByRole("button", { name: "Próxima" })).toBeDisabled();
  });

  it("deixa escolher quantos itens por página, até 100", async () => {
    const aoMudarTamanho = vi.fn();
    render(
      <TabelaPaginada
        itens={pessoas(20)}
        colunas={COLUNAS}
        obterChave={chave}
        pagina={1}
        itensPorPagina={20}
        totalItens={45}
        aoMudarPagina={vi.fn()}
        aoMudarTamanho={aoMudarTamanho}
      />,
    );
    const escolha = screen.getByLabelText("Por página");
    const opcoes = within(escolha)
      .getAllByRole("option")
      .map((o) => Number(o.getAttribute("value")));
    expect(Math.max(...opcoes)).toBe(100);

    await userEvent.selectOptions(escolha, "50");
    expect(aoMudarTamanho).toHaveBeenCalledWith(50);
  });
});
