import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { expect, test, vi } from "vitest";

import { consultarApi } from "@/lib/api/cliente";
import { CadastroMaterias } from "./cadastro-materias";

vi.mock("@/lib/api/cliente");

test("mostra o responsável e oferece os professores disponíveis ao editar", async () => {
  const materia = {
    id: 12,
    nome: "Banco de Dados",
    descricao: "",
    ativo: true,
    professor: { id: 2, nome: "Ana" },
  };
  vi.mocked(consultarApi).mockImplementation(
    async (caminho) =>
      (caminho.endsWith("materia_id=12")
        ? [materia.professor, { id: 3, nome: "Bruno" }]
        : [materia]) as never,
  );
  render(
    <QueryClientProvider client={new QueryClient()}>
      <CadastroMaterias />
    </QueryClientProvider>,
  );
  expect(await screen.findByText("Banco de Dados")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "Editar" }));
  const select = screen.getByRole("combobox");
  expect(await within(select).findByRole("option", { name: "Bruno" })).toBeInTheDocument();
  expect(select).toHaveValue("2");
  await userEvent.selectOptions(select, "3");
  await userEvent.click(screen.getByRole("button", { name: "Salvar" }));
  expect(consultarApi).toHaveBeenCalledWith("/api/v1/admin/materias/12", "PUT", {
    nome: "Banco de Dados",
    descricao: "",
    professor_id: 3,
  });
});
