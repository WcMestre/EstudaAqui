import { describe, expect, it } from "vitest";

import { destinoAposLogin } from "./areas";

describe("destinoAposLogin", () => {
  it("leva cada papel à sua área", () => {
    expect(destinoAposLogin(null, "admin")).toBe("/admin");
    expect(destinoAposLogin(null, "professor")).toBe("/professor");
    expect(destinoAposLogin(null, "aluno")).toBe("/aluno");
  });

  it("volta à página pedida quando ela é da própria área", () => {
    expect(destinoAposLogin("/professor/materia", "professor")).toBe("/professor/materia");
  });

  it("ignora páginas de outra área", () => {
    expect(destinoAposLogin("/admin", "aluno")).toBe("/aluno");
  });

  it("ignora endereços externos", () => {
    expect(destinoAposLogin("//site-malicioso.com", "aluno")).toBe("/aluno");
    expect(destinoAposLogin("https://site-malicioso.com", "aluno")).toBe("/aluno");
  });

  it("não confunde '/alunos' com a área '/aluno'", () => {
    expect(destinoAposLogin("/alunos", "aluno")).toBe("/aluno");
  });
});
