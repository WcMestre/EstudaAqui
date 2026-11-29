import { afterEach, describe, expect, it, vi } from "vitest";

import { ErroApi, enviarParaApi, requisitarApi } from "./cliente";

describe("cliente HTTP da API", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("envia POST com JSON e credentials include e retorna dados", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ ok: true }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const resultado = await enviarParaApi<{ ok: boolean }>("/api/v1/teste", { nome: "Ana" });

    expect(resultado).toEqual({ ok: true });
    expect(fetchMock).toHaveBeenCalledWith(
      "http://localhost:8000/api/v1/teste",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ nome: "Ana" }),
        credentials: "include",
      }),
    );
  });

  it("lança ErroApi com código e mensagem quando a resposta não é ok", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 400,
        json: async () => ({ codigo: "email_invalido", mensagem: "E-mail inválido." }),
      }),
    );

    await expect(
      requisitarApi("/api/v1/auth/login", { metodo: "POST", corpo: {} }),
    ).rejects.toMatchObject({
      name: "ErroApi",
      status: 400,
      codigo: "email_invalido",
      message: "E-mail inválido.",
    } satisfies Partial<ErroApi>);
  });

  it("lança ErroApi sem_conexao quando fetch falha na rede", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network down")));

    await expect(requisitarApi("/api/v1/saude")).rejects.toBeInstanceOf(ErroApi);
    await expect(requisitarApi("/api/v1/saude")).rejects.toMatchObject({
      status: 0,
      codigo: "sem_conexao",
    });
  });
});
