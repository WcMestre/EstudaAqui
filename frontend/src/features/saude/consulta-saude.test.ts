import { afterEach, describe, expect, it, vi } from "vitest";

import { consultarSaudeApi } from "./consulta-saude";

describe("consultarSaudeApi", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("consulta /api/v1/saude e retorna o estado", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ status: "ok", ambiente: "desenvolvimento" }),
      }),
    );

    const resposta = await consultarSaudeApi();
    expect(resposta.status).toBe("ok");
  });
});
