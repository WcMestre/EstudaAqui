import { describe, expect, it } from "vitest";

import { tokenExpirado } from "./jwt";

function fazerToken(payload: object): string {
  const b64 = (objeto: object) => Buffer.from(JSON.stringify(objeto)).toString("base64url");
  return `${b64({ alg: "HS256", typ: "JWT" })}.${b64(payload)}.assinatura`;
}

describe("tokenExpirado", () => {
  const agora = 1_700_000_000_000;

  it("token com validade no futuro não está expirado", () => {
    expect(tokenExpirado(fazerToken({ exp: agora / 1000 + 600 }), agora)).toBe(false);
  });

  it("token com validade no passado está expirado", () => {
    expect(tokenExpirado(fazerToken({ exp: agora / 1000 - 1 }), agora)).toBe(true);
  });

  it("token malformado ou sem validade conta como expirado", () => {
    expect(tokenExpirado("lixo", agora)).toBe(true);
    expect(tokenExpirado(fazerToken({ sub: "1" }), agora)).toBe(true);
  });
});
