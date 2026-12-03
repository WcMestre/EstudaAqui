import { screen, within } from "@testing-library/react";
import { expect, it } from "vitest";

import { renderizar } from "@/testes/utilitarios";

import { EstruturaPainelAluno } from "./estrutura-painel-aluno";
import { NavegacaoAluno } from "./navegacao-aluno";

const destinos = [
  { caminho: "/aluno", rotulo: "Minhas matérias" },
  { caminho: "/aluno/materias/3", rotulo: "História" },
];

it("expande o menu, indica a página atual e fecha com Escape devolvendo o foco", async () => {
  const { usuario } = renderizar(
    <NavegacaoAluno destinos={destinos} caminhoAtual="/aluno/materias/3" />,
  );
  const botao = screen.getByRole("button", { name: "Abrir menu" });
  expect(botao).toHaveAttribute("aria-expanded", "false");
  await usuario.click(botao);
  expect(botao).toHaveAttribute("aria-expanded", "true");
  const navegacao = screen.getByRole("navigation", { name: "Navegação do aluno" });
  expect(navegacao.id).toBe(botao.getAttribute("aria-controls"));
  const atual = within(navegacao).getByRole("link", { name: "História" });
  expect(atual).toHaveAttribute("aria-current", "page");
  atual.focus();
  await usuario.keyboard("{Escape}");
  expect(botao).toHaveAttribute("aria-expanded", "false");
  expect(botao).toHaveFocus();
});

it("renderiza o conteúdo da tela em um marco separado do menu", () => {
  renderizar(
    <EstruturaPainelAluno destinos={destinos} caminhoAtual="/aluno">
      <h1>Minhas matérias</h1>
    </EstruturaPainelAluno>,
  );
  expect(
    within(screen.getByRole("main")).getByRole("heading", { name: "Minhas matérias" }),
  ).toBeVisible();
});
