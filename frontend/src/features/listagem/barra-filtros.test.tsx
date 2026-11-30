import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { BarraFiltros } from "./barra-filtros";
import type { Filtros } from "./parametros";

const padrao: Filtros = { busca: "", ativo: "ativos", pagina: 1, tamanho: 20, extras: {} };

beforeEach(() => vi.useFakeTimers());
afterEach(() => vi.useRealTimers());

const passar = (ms: number) => act(() => void vi.advanceTimersByTime(ms));
const digitar = (texto: string) =>
  fireEvent.change(screen.getByLabelText("Buscar"), { target: { value: texto } });

describe("BarraFiltros — busca com debounce de 300 ms", () => {
  it("só busca 300 ms depois de parar de digitar", () => {
    const aoMudar = vi.fn();
    render(<BarraFiltros filtros={padrao} aoMudar={aoMudar} />);

    digitar("j");
    passar(200);
    digitar("joa");
    passar(299);
    expect(aoMudar).not.toHaveBeenCalled();

    passar(1);
    expect(aoMudar).toHaveBeenCalledTimes(1);
    expect(aoMudar).toHaveBeenCalledWith({ busca: "joa" });
  });

  it("não busca na primeira renderização", () => {
    const aoMudar = vi.fn();
    render(<BarraFiltros filtros={padrao} aoMudar={aoMudar} />);

    passar(1000);

    expect(aoMudar).not.toHaveBeenCalled();
  });

  it("não busca depois que a tela some (evita chamada tardia)", () => {
    const aoMudar = vi.fn();
    const { unmount } = render(<BarraFiltros filtros={padrao} aoMudar={aoMudar} />);

    digitar("ana");
    unmount();
    passar(1000);

    expect(aoMudar).not.toHaveBeenCalled();
  });

  it("usa sempre a versão mais recente de aoMudar (sem filtros velhos)", () => {
    const antigo = vi.fn();
    const novo = vi.fn();
    const { rerender } = render(<BarraFiltros filtros={padrao} aoMudar={antigo} />);

    digitar("ana");
    rerender(<BarraFiltros filtros={padrao} aoMudar={novo} />);
    passar(300);

    expect(antigo).not.toHaveBeenCalled();
    expect(novo).toHaveBeenCalledWith({ busca: "ana" });
  });
});

describe("BarraFiltros — campo e URL", () => {
  it("mostra a busca que veio da URL", () => {
    render(<BarraFiltros filtros={{ ...padrao, busca: "ana" }} aoMudar={vi.fn()} />);

    expect(screen.getByLabelText("Buscar")).toHaveValue("ana");
  });

  it("o campo acompanha a URL quando ela muda por fora (botão voltar)", () => {
    const { rerender } = render(
      <BarraFiltros filtros={{ ...padrao, busca: "ana" }} aoMudar={vi.fn()} />,
    );

    rerender(<BarraFiltros filtros={{ ...padrao, busca: "" }} aoMudar={vi.fn()} />);

    expect(screen.getByLabelText("Buscar")).toHaveValue("");
  });

  it("não apaga o que a pessoa está digitando quando a URL do envio anterior chega", () => {
    const aoMudar = vi.fn();
    const { rerender } = render(<BarraFiltros filtros={padrao} aoMudar={aoMudar} />);

    digitar("a");
    passar(300); // envia "a"
    digitar("ab"); // a pessoa continua digitando antes da URL atualizar
    rerender(<BarraFiltros filtros={{ ...padrao, busca: "a" }} aoMudar={aoMudar} />); // chega a URL "a"

    expect(screen.getByLabelText("Buscar")).toHaveValue("ab");
  });
});

describe("BarraFiltros — situação", () => {
  it("oferece ativos, inativos e todos, com 'ativos' por padrão", () => {
    render(<BarraFiltros filtros={padrao} aoMudar={vi.fn()} />);

    const escolha = screen.getByLabelText("Situação") as HTMLSelectElement;
    expect([...escolha.options].map((opcao) => opcao.text)).toEqual([
      "Ativos",
      "Inativos",
      "Todos",
    ]);
    expect(escolha.value).toBe("ativos");
  });

  it("trocar a situação aplica na hora, sem esperar o debounce", () => {
    const aoMudar = vi.fn();
    render(<BarraFiltros filtros={padrao} aoMudar={aoMudar} />);

    fireEvent.change(screen.getByLabelText("Situação"), { target: { value: "inativos" } });

    expect(aoMudar).toHaveBeenCalledWith({ ativo: "inativos" });
  });

  it("aceita filtros extras da tela (ex.: turma em alunos)", () => {
    render(
      <BarraFiltros filtros={padrao} aoMudar={vi.fn()}>
        <span>filtro de turma</span>
      </BarraFiltros>,
    );

    expect(screen.getByText("filtro de turma")).toBeVisible();
  });
});
