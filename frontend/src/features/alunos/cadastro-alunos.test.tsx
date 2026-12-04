import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";

import { consultarApi, ErroApi } from "@/lib/api/cliente";
import { CadastroAlunos } from "./cadastro-alunos";

vi.mock("@/lib/api/cliente", async (importar) => ({
  ...(await importar<typeof import("@/lib/api/cliente")>()),
  consultarApi: vi.fn(),
}));

const maria = {
  id: 7,
  nome: "Maria Souza",
  email: "maria@example.com",
  matricula: "2026001",
  ativo: true,
};

function abrir() {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <CadastroAlunos />
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  vi.mocked(consultarApi).mockReset();
});

test("lista os alunos com e-mail, matrícula e situação", async () => {
  vi.mocked(consultarApi).mockResolvedValue([
    maria,
    {
      ...maria,
      id: 8,
      nome: "Zeca",
      email: "zeca@example.com",
      matricula: "2026002",
      ativo: false,
    },
  ]);
  abrir();

  expect(await screen.findByText("Maria Souza")).toBeInTheDocument();
  expect(screen.getByText("maria@example.com")).toBeInTheDocument();
  expect(screen.getByText("2026001")).toBeInTheDocument();
  expect(screen.getByText("Ativo")).toBeInTheDocument();
  expect(screen.getByText("Inativo")).toBeInTheDocument();
});

test("avisa quando não há alunos", async () => {
  vi.mocked(consultarApi).mockResolvedValue([]);
  abrir();

  expect(await screen.findByText("Nenhum aluno cadastrado.")).toBeInTheDocument();
});

test("cadastra um aluno enviando a senha provisória", async () => {
  vi.mocked(consultarApi).mockResolvedValue([]);
  abrir();
  await userEvent.click(await screen.findByRole("button", { name: "Novo aluno" }));

  await userEvent.type(screen.getByLabelText(/^Nome/), "Maria Souza");
  await userEvent.type(screen.getByLabelText(/^E-mail/), "maria@example.com");
  await userEvent.type(screen.getByLabelText(/^Matrícula/), "2026001");
  await userEvent.type(screen.getByLabelText(/^Senha provisória/), "Provisoria123");
  await userEvent.click(screen.getByRole("button", { name: "Salvar" }));

  expect(consultarApi).toHaveBeenCalledWith("/api/v1/admin/alunos", "POST", {
    nome: "Maria Souza",
    email: "maria@example.com",
    matricula: "2026001",
    senha_provisoria: "Provisoria123",
  });
});

test("mostra a mensagem clara quando e-mail ou matrícula já existem", async () => {
  vi.mocked(consultarApi).mockImplementation(async (_caminho, metodo) => {
    if (metodo === "POST")
      throw new ErroApi(409, "matricula_duplicada", "Já existe um aluno com esta matrícula.");
    return [] as never;
  });
  abrir();
  await userEvent.click(await screen.findByRole("button", { name: "Novo aluno" }));
  await userEvent.type(screen.getByLabelText(/^Nome/), "Maria");
  await userEvent.type(screen.getByLabelText(/^E-mail/), "m@example.com");
  await userEvent.type(screen.getByLabelText(/^Matrícula/), "2026001");
  await userEvent.type(screen.getByLabelText(/^Senha provisória/), "Provisoria123");
  await userEvent.click(screen.getByRole("button", { name: "Salvar" }));

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Já existe um aluno com esta matrícula.",
  );
});

test("edita um aluno sem pedir nem enviar senha", async () => {
  vi.mocked(consultarApi).mockResolvedValue([maria]);
  abrir();
  await userEvent.click(await screen.findByRole("button", { name: "Editar" }));

  expect(screen.queryByLabelText(/Senha provisória/)).not.toBeInTheDocument();
  expect(screen.getByLabelText(/^Matrícula/)).toHaveValue("2026001");
  await userEvent.clear(screen.getByLabelText(/^Nome/));
  await userEvent.type(screen.getByLabelText(/^Nome/), "Maria Nova");
  await userEvent.click(screen.getByRole("button", { name: "Salvar" }));

  expect(consultarApi).toHaveBeenCalledWith("/api/v1/admin/alunos/7", "PUT", {
    nome: "Maria Nova",
    email: "maria@example.com",
    matricula: "2026001",
  });
});

test("inativa e reativa um aluno", async () => {
  vi.mocked(consultarApi).mockResolvedValue([maria]);
  abrir();

  await userEvent.click(await screen.findByRole("button", { name: "Inativar" }));

  expect(consultarApi).toHaveBeenCalledWith("/api/v1/admin/alunos/7/ativo", "PATCH", {
    ativo: false,
  });
});

test("pede login quando a sessão expirou", async () => {
  vi.mocked(consultarApi).mockRejectedValue(
    new ErroApi(401, "nao_autenticado", "Sua sessão expirou. Entre novamente."),
  );
  abrir();

  expect(await screen.findByRole("alert")).toHaveTextContent("Sua sessão expirou");
  expect(screen.getByRole("link", { name: "Entrar" })).toHaveAttribute("href", "/login");
});
