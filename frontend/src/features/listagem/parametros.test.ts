import { describe, expect, it } from "vitest";

import { aplicarMudanca, lerFiltros, montarQueryString, type Filtros } from "./parametros";

const url = (texto: string) => new URLSearchParams(texto);
const padrao: Filtros = { busca: "", ativo: "ativos", pagina: 1, tamanho: 20, extras: {} };

describe("lerFiltros", () => {
  it("sem parâmetros usa os padrões (ativos, página 1, 20 por página)", () => {
    expect(lerFiltros(url(""))).toEqual(padrao);
  });

  it("lê busca, situação, página e tamanho", () => {
    expect(lerFiltros(url("busca=joão&ativo=inativos&pagina=3&tamanho=50"))).toEqual({
      busca: "joão",
      ativo: "inativos",
      pagina: 3,
      tamanho: 50,
      extras: {},
    });
  });

  it("valores inválidos voltam ao padrão", () => {
    const filtros = lerFiltros(url("ativo=talvez&pagina=-2&tamanho=abc"));
    expect(filtros).toMatchObject({ ativo: "ativos", pagina: 1, tamanho: 20 });
  });

  it("limita o tamanho a 100", () => {
    expect(lerFiltros(url("tamanho=5000")).tamanho).toBe(100);
  });

  it("lê só os filtros extras pedidos", () => {
    expect(lerFiltros(url("turma_id=7&outro=1"), ["turma_id"]).extras).toEqual({ turma_id: "7" });
  });
});

describe("montarQueryString", () => {
  it("omite os valores padrão", () => {
    expect(montarQueryString(padrao)).toBe("");
  });

  it("inclui só o que foge do padrão", () => {
    expect(montarQueryString({ ...padrao, busca: " ana ", ativo: "todos", pagina: 2 })).toBe(
      "busca=ana&ativo=todos&pagina=2",
    );
  });

  it("ida e volta: o que vai para a URL é lido de volta igual", () => {
    const filtros: Filtros = {
      busca: "Zélia Árvore",
      ativo: "inativos",
      pagina: 4,
      tamanho: 50,
      extras: { turma_id: "9" },
    };
    expect(lerFiltros(url(montarQueryString(filtros)), ["turma_id"])).toEqual(filtros);
  });

  it("para a API, inclui os padrões", () => {
    expect(montarQueryString(padrao, { incluirPadroes: true })).toBe(
      "ativo=ativos&pagina=1&tamanho=20",
    );
  });

  it("não deixa a busca virar outro parâmetro", () => {
    expect(montarQueryString({ ...padrao, busca: "a&ativo=todos" })).toBe(
      "busca=a%26ativo%3Dtodos",
    );
  });
});

describe("aplicarMudanca", () => {
  it("mudar busca, situação, tamanho ou filtro extra volta para a página 1", () => {
    const filtros = { ...padrao, pagina: 5 };
    expect(aplicarMudanca(filtros, { busca: "x" }).pagina).toBe(1);
    expect(aplicarMudanca(filtros, { ativo: "todos" }).pagina).toBe(1);
    expect(aplicarMudanca(filtros, { tamanho: 50 }).pagina).toBe(1);
    expect(aplicarMudanca(filtros, { extras: { turma_id: "2" } }).pagina).toBe(1);
  });

  it("mudar a página mantém a página pedida e os demais filtros", () => {
    const filtros = { ...padrao, busca: "ana", extras: { turma_id: "2" } };
    expect(aplicarMudanca(filtros, { pagina: 3 })).toEqual({ ...filtros, pagina: 3 });
  });
});
