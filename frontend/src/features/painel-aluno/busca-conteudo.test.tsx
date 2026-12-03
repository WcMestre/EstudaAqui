import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";

import { consultarApi } from "@/lib/api/cliente";
import { BuscaConteudo } from "./busca-conteudo";

vi.mock("@/lib/api/cliente");

test("aguarda o debounce e destaca uma correspondência acentuada", async () => {
  vi.mocked(consultarApi).mockResolvedValue({
    itens: [
      {
        id: 1,
        materia_id: 3,
        materia_nome: "Banco de Dados",
        topico_titulo: "Teoria",
        titulo: "Introdução",
        descricao: "",
        tipo: "aviso",
        publicada_em: "2026-11-01T15:00:00Z",
      },
    ],
    total: 1,
    pagina: 1,
    tamanho: 20,
  });
  render(
    <QueryClientProvider client={new QueryClient()}>
      <BuscaConteudo materiaId="3" />
    </QueryClientProvider>,
  );
  await userEvent.type(screen.getByRole("searchbox"), "introducao");
  expect(consultarApi).not.toHaveBeenCalled();
  const link = await screen.findByRole("link", { name: "Introdução" });
  expect(link).toHaveAttribute("href", "/aluno/materias/3#publicacao-1");
  expect(link.querySelector("mark")).toHaveTextContent("Introdução");
  expect(consultarApi).toHaveBeenCalledWith(
    "/api/v1/aluno/busca?q=introducao&pagina=1&materia_id=3",
  );
});
