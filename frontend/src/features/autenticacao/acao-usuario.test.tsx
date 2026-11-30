import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { irPara } from "@/lib/navegacao";
import { renderizar } from "@/testes/utilitarios";

import { AcaoUsuario } from "./acao-usuario";

vi.mock("@/lib/navegacao", () => ({ irPara: vi.fn() }));

const PROFESSOR = { id: 2, nome: "Paulo Prof", email: "paulo@example.com", papel: "professor" };

function simularRotas(rotas: Record<string, Response>) {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (entrada, opcoes) => {
    const chave = `${opcoes?.method ?? "GET"} ${new URL(String(entrada)).pathname}`;
    const resposta = rotas[chave];
    if (!resposta) throw new Error(`rota não simulada: ${chave}`);
    return resposta.clone();
  });
}

const json = (status: number, corpo: unknown) =>
  new Response(JSON.stringify(corpo), { status, headers: { "Content-Type": "application/json" } });

beforeEach(() => vi.mocked(irPara).mockClear());

describe("AcaoUsuario (cabeçalho)", () => {
  it("mostra o link 'Entrar' para quem não entrou", async () => {
    simularRotas({
      "GET /api/v1/auth/eu": json(401, { codigo: "nao_autenticado", mensagem: "Faça login." }),
    });

    renderizar(<AcaoUsuario />);

    expect(await screen.findByRole("link", { name: "Entrar" })).toHaveAttribute("href", "/login");
    expect(screen.queryByRole("button", { name: "Sair" })).not.toBeInTheDocument();
  });

  it("mostra nome, papel e o botão 'Sair' para quem entrou", async () => {
    simularRotas({ "GET /api/v1/auth/eu": json(200, PROFESSOR) });

    renderizar(<AcaoUsuario />);

    expect(await screen.findByText("Paulo Prof")).toBeVisible();
    expect(screen.getByText("(Professor)")).toBeVisible();
    expect(screen.getByRole("button", { name: "Sair" })).toBeEnabled();
  });

  it("'Sair' encerra a sessão na API e volta ao login", async () => {
    const fetch = simularRotas({
      "GET /api/v1/auth/eu": json(200, PROFESSOR),
      "POST /api/v1/auth/logout": new Response(null, { status: 204 }),
    });
    const { usuario } = renderizar(<AcaoUsuario />);

    await usuario.click(await screen.findByRole("button", { name: "Sair" }));

    await waitFor(() => expect(irPara).toHaveBeenCalledWith("/login"));
    const chamadas = fetch.mock.calls.map(([url, opcoes]) => `${opcoes?.method ?? "GET"} ${url}`);
    expect(chamadas.some((c) => c.startsWith("POST") && c.includes("/api/v1/auth/logout"))).toBe(
      true,
    );
  });

  it("se a API falhar ao sair, avisa e NÃO finge que saiu", async () => {
    simularRotas({
      "GET /api/v1/auth/eu": json(200, PROFESSOR),
      "POST /api/v1/auth/logout": json(500, { codigo: "erro_inesperado", mensagem: "Erro." }),
    });
    const { usuario } = renderizar(<AcaoUsuario />);

    await usuario.click(await screen.findByRole("button", { name: "Sair" }));

    expect(await screen.findByText("Não foi possível sair. Tente de novo.")).toBeVisible();
    expect(irPara).not.toHaveBeenCalled();
  });
});
