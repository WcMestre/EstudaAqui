import { screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { renderizar } from "@/testes/utilitarios";

import { ConteudoFormatado, LinkExterno } from "./conteudo";
import { FormularioPublicacao } from "./formulario-publicacao";

it("preserva a formatação do aviso e descarta HTML fora da lista de permissões", () => {
  const { container } = renderizar(
    <ConteudoFormatado
      html={
        '<h2>Notícias</h2><ul><li><strong>Aula</strong></li></ul><script>ignorar()</script><a href="javascript:void(0)" onclick="ignorar()">abrir</a>'
      }
    />,
  );
  expect(screen.getByRole("heading", { name: "Notícias" })).toBeVisible();
  expect(screen.getByRole("listitem")).toHaveTextContent("Aula");
  expect(container.querySelector("script")).toBeNull();
  expect(screen.getByText("abrir")).not.toHaveAttribute("href");
});

it("abre link válido em nova aba com isolamento", () => {
  const { rerender } = renderizar(<LinkExterno url="https://example.com" titulo="Portal" />);
  const link = screen.getByRole("link", { name: "Portal" });
  expect(link).toHaveAttribute("target", "_blank");
  expect(link).toHaveAttribute("rel", "noopener noreferrer");
  rerender(<LinkExterno url="data:text/html,invalido" titulo="Portal" />);
  expect(screen.queryByRole("link")).not.toBeInTheDocument();
});

it("envia link e tópico escolhido sem aceitar outros esquemas", async () => {
  const salvar = vi.fn().mockResolvedValue(undefined);
  const { usuario } = renderizar(
    <FormularioPublicacao topicos={[{ id: 3, titulo: "Aulas" }]} salvar={salvar} />,
  );
  await usuario.selectOptions(screen.getByLabelText("Tipo de publicação"), "link");
  await usuario.type(screen.getByLabelText("Título"), "Portal");
  await usuario.selectOptions(screen.getByLabelText("Tópico"), "3");
  await usuario.type(screen.getByLabelText("Descrição"), "Material extra");
  await usuario.type(screen.getByLabelText("Endereço"), "ftp://example.com");
  await usuario.click(screen.getByRole("button", { name: "Salvar publicação" }));
  expect(screen.getByRole("alert")).toHaveTextContent("HTTP ou HTTPS");
  expect(salvar).not.toHaveBeenCalled();
  await usuario.clear(screen.getByLabelText("Endereço"));
  await usuario.type(screen.getByLabelText("Endereço"), "https://example.com/material");
  await usuario.click(screen.getByRole("button", { name: "Salvar publicação" }));
  expect(salvar).toHaveBeenCalledWith({
    tipo: "link",
    titulo: "Portal",
    descricao: "Material extra",
    url: "https://example.com/material",
    topico_id: 3,
  });
});
