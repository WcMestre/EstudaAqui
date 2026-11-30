import { screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { corpoEnviado, renderizar, simularApi } from "@/testes/utilitarios";

import { FormLogin } from "./form-login";

const { substituir } = vi.hoisted(() => ({ substituir: vi.fn() }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: substituir }),
  useSearchParams: () => new URLSearchParams(window.location.search),
}));

const ALUNO = { id: 1, nome: "Alice Aluna", email: "alice@example.com", papel: "aluno" };

async function preencherEEnviar(
  usuario: ReturnType<typeof renderizar>["usuario"],
  email = "alice@example.com",
  senha = "SenhaForte123",
) {
  await usuario.type(screen.getByLabelText("E-mail"), email);
  await usuario.type(screen.getByLabelText("Senha"), senha);
  await usuario.click(screen.getByRole("button", { name: "Entrar" }));
}

beforeEach(() => substituir.mockClear());

describe("Tela de login", () => {
  // Critério de aceite C1 da issue #6.
  it("mostra o link 'Esqueci minha senha' apontando para /esqueci-senha", () => {
    renderizar(<FormLogin />);

    const link = screen.getByRole("link", { name: "Esqueci minha senha" });

    expect(link).toHaveAttribute("href", "/esqueci-senha");
  });

  it("pede e-mail e senha antes de falar com a API", async () => {
    const fetch = simularApi(200, ALUNO);
    const { usuario } = renderizar(<FormLogin />);

    await usuario.click(screen.getByRole("button", { name: "Entrar" }));

    expect(await screen.findByText("Informe um e-mail válido.")).toBeVisible();
    expect(screen.getByText("Informe sua senha.")).toBeVisible();
    expect(fetch).not.toHaveBeenCalled();
  });

  it("mostra e oculta a senha", async () => {
    const { usuario } = renderizar(<FormLogin />);
    const senha = screen.getByLabelText("Senha");

    expect(senha).toHaveAttribute("type", "password");
    await usuario.click(screen.getByRole("button", { name: "Mostrar" }));
    expect(senha).toHaveAttribute("type", "text");
    await usuario.click(screen.getByRole("button", { name: "Ocultar" }));
    expect(senha).toHaveAttribute("type", "password");
  });

  it("entra e leva o aluno para a área do aluno", async () => {
    const fetch = simularApi(200, ALUNO);
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    await waitFor(() => expect(substituir).toHaveBeenCalledWith("/aluno"));
    expect(corpoEnviado(fetch)).toEqual({ email: "alice@example.com", senha: "SenhaForte123" });
    expect(String(fetch.mock.calls[0][0])).toContain("/api/v1/auth/login");
  });

  it("leva o professor para a área do professor", async () => {
    simularApi(200, { ...ALUNO, papel: "professor" });
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    await waitFor(() => expect(substituir).toHaveBeenCalledWith("/professor"));
  });

  it("volta à página que a pessoa queria abrir, se for da própria área", async () => {
    window.history.replaceState(null, "", "/login?proximo=%2Faluno%2Fatividades");
    simularApi(200, ALUNO);
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    await waitFor(() => expect(substituir).toHaveBeenCalledWith("/aluno/atividades"));
  });

  it("não segue um endereço externo vindo da URL", async () => {
    window.history.replaceState(null, "", "/login?proximo=%2F%2Fsite-malicioso.com");
    simularApi(200, ALUNO);
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    await waitFor(() => expect(substituir).toHaveBeenCalledWith("/aluno"));
  });

  it("mostra a mensagem da API quando as credenciais estão erradas", async () => {
    simularApi(401, { codigo: "credenciais_invalidas", mensagem: "E-mail ou senha incorretos." });
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    expect(await screen.findByText("E-mail ou senha incorretos.")).toBeVisible();
    expect(substituir).not.toHaveBeenCalled();
  });

  it("mostra o aviso de limite de tentativas", async () => {
    simularApi(429, {
      codigo: "muitas_tentativas",
      mensagem: "Muitas tentativas de login. Aguarde um minuto e tente novamente.",
    });
    const { usuario } = renderizar(<FormLogin />);

    await preencherEEnviar(usuario);

    expect(await screen.findByText(/Aguarde um minuto/)).toBeVisible();
  });

  it("avisa que a sessão expirou quando vem do aviso na URL", () => {
    window.history.replaceState(null, "", "/login?aviso=sessao-expirada");
    renderizar(<FormLogin />);

    expect(screen.getByText("Sua sessão expirou. Entre novamente para continuar.")).toBeVisible();
  });

  it("não mostra o aviso de sessão expirada em um login normal", () => {
    renderizar(<FormLogin />);

    expect(screen.queryByText(/sessão expirou/)).not.toBeInTheDocument();
  });
});
