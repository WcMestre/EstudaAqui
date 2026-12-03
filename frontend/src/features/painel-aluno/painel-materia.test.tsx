import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";

import { consultarApi } from "@/lib/api/cliente";
import { PainelMateria } from "./painel-materia";

vi.mock("@/lib/api/cliente");

test("exibe tópicos recolhíveis e metadados da publicação", async () => {
  vi.mocked(consultarApi).mockResolvedValue({
    materia: { id: 1, nome: "Banco de Dados", descricao: "" },
    topicos: [
      {
        titulo: "Geral",
        publicacoes: [
          {
            id: 1,
            titulo: "Introdução",
            descricao: "Primeira aula",
            tipo: "aviso",
            publicada_em: "2026-11-01T15:00:00Z",
          },
        ],
      },
    ],
  });
  render(
    <QueryClientProvider client={new QueryClient()}>
      <PainelMateria materiaId="1" />
    </QueryClientProvider>,
  );
  expect(await screen.findByRole("heading", { name: "Banco de Dados" })).toBeInTheDocument();
  expect(screen.getByText("Geral").closest("details")).toHaveAttribute("open");
  expect(screen.getByText("Primeira aula")).toBeInTheDocument();
  expect(screen.getByText("01/11/2026")).toBeInTheDocument();
});
