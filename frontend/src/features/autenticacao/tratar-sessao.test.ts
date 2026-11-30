import { beforeEach, describe, expect, it, vi } from "vitest";

import { ErroApi } from "@/lib/api/cliente";
import { irPara } from "@/lib/navegacao";

import { tratarErroDeSessao } from "./tratar-sessao";

vi.mock("@/lib/navegacao", () => ({ irPara: vi.fn() }));

beforeEach(() => vi.mocked(irPara).mockClear());

describe("tratarErroDeSessao", () => {
  it("sessão expirada volta ao login com o aviso", () => {
    window.history.replaceState(null, "", "/aluno");

    tratarErroDeSessao(new ErroApi(401, "sessao_expirada", "Sua sessão expirou."));

    expect(irPara).toHaveBeenCalledWith("/login?aviso=sessao-expirada");
  });

  it("não redireciona se a pessoa já está no login (evita laço)", () => {
    window.history.replaceState(null, "", "/login");

    tratarErroDeSessao(new ErroApi(401, "sessao_expirada", "Sua sessão expirou."));

    expect(irPara).not.toHaveBeenCalled();
  });

  it.each([
    new ErroApi(401, "nao_autenticado", "Faça login."),
    new ErroApi(401, "credenciais_invalidas", "E-mail ou senha incorretos."),
    new ErroApi(0, "sem_conexao", "Sem conexão."),
    new Error("qualquer outro erro"),
  ])("ignora outros erros (%s)", (erro) => {
    window.history.replaceState(null, "", "/aluno");

    tratarErroDeSessao(erro);

    expect(irPara).not.toHaveBeenCalled();
  });
});
