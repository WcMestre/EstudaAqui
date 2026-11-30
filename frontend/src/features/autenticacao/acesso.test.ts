import { describe, expect, it } from "vitest";

import { decidirAcesso } from "./acesso";

const AGORA = 1_700_000_000_000;

function fazerToken(expEmSegundos: number): string {
  const b64 = (objeto: object) => Buffer.from(JSON.stringify(objeto)).toString("base64url");
  return `${b64({ alg: "HS256" })}.${b64({ sub: "1", exp: expEmSegundos })}.x`;
}

describe("decidirAcesso", () => {
  it.each(["/", "/login", "/esqueci-senha", "/redefinir-senha", "/acesso-negado"])(
    "libera a tela pública %s mesmo sem entrar",
    (caminho) => {
      expect(decidirAcesso(caminho, undefined, AGORA)).toEqual({
        tipo: "liberar",
        protegida: false,
      });
    },
  );

  it.each(["/aluno", "/professor", "/admin", "/admin/alunos", "/qualquer-outra"])(
    "sem sessão, %s vai para o login guardando o destino",
    (caminho) => {
      expect(decidirAcesso(caminho, undefined, AGORA)).toEqual({
        tipo: "ir-para-login",
        proximo: caminho,
      });
    },
  );

  it("sessão vencida vai para o login com o aviso e apaga o cookie", () => {
    const vencido = fazerToken(AGORA / 1000 - 60);
    expect(decidirAcesso("/aluno", vencido, AGORA)).toEqual({
      tipo: "ir-para-login",
      aviso: "sessao-expirada",
      apagarCookie: true,
    });
  });

  it("sessão válida libera a tela protegida", () => {
    const valido = fazerToken(AGORA / 1000 + 600);
    expect(decidirAcesso("/aluno", valido, AGORA)).toEqual({ tipo: "liberar", protegida: true });
  });

  it("cookie sem formato de token é tratado como sessão vencida", () => {
    expect(decidirAcesso("/aluno", "lixo", AGORA)).toMatchObject({ aviso: "sessao-expirada" });
  });

  it("'/loginx' não é a tela de login", () => {
    expect(decidirAcesso("/loginx", undefined, AGORA).tipo).toBe("ir-para-login");
  });
});
