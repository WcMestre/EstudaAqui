import { screen, within } from "@testing-library/react";
import { describe, expect, test, vi } from "vitest";

import { renderizar, simularApi, simularApiForaDoAr } from "@/testes/utilitarios";
import type { PainelMateria } from "./api";
import { PainelProfessor } from "./painel-professor";

const materia: PainelMateria = {
  id: 7,
  nome: "Banco de Dados",
  descricao: "Modelagem e SQL",
  ativo: true,
  professor: { id: 3, nome: "Ana" },
  turmas: [],
  conteudos: [],
};

const SEM_MATERIA = {
  codigo: "professor_sem_materia",
  mensagem: "Você ainda não é responsável por nenhuma matéria. Procure o administrador.",
};

describe("PainelProfessor", () => {
  test("mostra o esqueleto enquanto carrega", () => {
    vi.spyOn(globalThis, "fetch").mockReturnValue(new Promise(() => {}));
    renderizar(<PainelProfessor />);
    expect(screen.getByRole("status")).toHaveTextContent("Carregando sua matéria…");
    expect(screen.queryByRole("heading", { level: 1 })).not.toBeInTheDocument();
  });

  test("pede a matéria da sessão, sem enviar id", async () => {
    const fetch = simularApi(200, materia);
    renderizar(<PainelProfessor />);
    await screen.findByRole("heading", { level: 1, name: "Banco de Dados" });
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(String(fetch.mock.calls[0]?.[0])).toMatch(/\/api\/v1\/professor\/materia$/);
  });

  test("mostra cabeçalho, turmas com número de alunos e conteúdos em ordem de títulos", async () => {
    simularApi(200, {
      ...materia,
      turmas: [
        { id: 1, nome: "3º A", periodo: "Manhã", total_alunos: 32 },
        { id: 2, nome: "3º B", periodo: "Noite", total_alunos: 1 },
      ],
      conteudos: [
        { id: 9, tipo: "aviso", titulo: "Boas-vindas", criado_em: "2026-03-02T12:00:00Z" },
      ],
    });
    renderizar(<PainelProfessor />);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Banco de Dados" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Modelagem e SQL")).toBeInTheDocument();
    expect(screen.getByText("Ativa")).toBeInTheDocument();

    const turmas = screen.getByRole("region", { name: "Turmas" });
    const cartoes = within(turmas).getAllByRole("listitem");
    expect(cartoes).toHaveLength(2);
    expect(within(cartoes[0]!).getByRole("heading", { level: 3 })).toHaveTextContent("3º A");
    expect(cartoes[0]).toHaveTextContent("Manhã");
    expect(cartoes[0]).toHaveTextContent("32 alunos");
    expect(cartoes[1]).toHaveTextContent("1 aluno");

    const conteudos = screen.getByRole("region", { name: "Conteúdos publicados" });
    expect(within(conteudos).getByRole("heading", { level: 3 })).toHaveTextContent("Boas-vindas");
    expect(conteudos).toHaveTextContent("Aviso · publicado em 02/03/2026");

    const niveis = screen.getAllByRole("heading").map((titulo) => Number(titulo.tagName[1]));
    expect(niveis).toEqual([1, 2, 3, 3, 2, 3]);
  });

  test("avisa quando não há turmas nem conteúdos", async () => {
    simularApi(200, materia);
    renderizar(<PainelProfessor />);
    expect(await screen.findByText("Nenhuma turma vinculada ainda.")).toBeInTheDocument();
    expect(screen.getByText("Nenhum conteúdo publicado ainda.")).toBeInTheDocument();
    expect(screen.queryByRole("listitem")).not.toBeInTheDocument();
  });

  test("orienta o professor sem matéria a procurar o administrador", async () => {
    simularApi(404, SEM_MATERIA);
    renderizar(<PainelProfessor />);
    const aviso = await screen.findByRole("alert");
    expect(aviso).toHaveTextContent("Nenhuma matéria vinculada");
    expect(aviso).toHaveTextContent("Procure o administrador");
    expect(screen.getByRole("heading", { level: 1, name: "Minha matéria" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Nova publicação" })).not.toBeInTheDocument();
  });

  test("matéria inativa: avisa e bloqueia nova publicação com explicação", async () => {
    simularApi(200, { ...materia, ativo: false });
    const { usuario } = renderizar(<PainelProfessor />);
    const aviso = await screen.findByRole("alert");
    expect(aviso).toHaveTextContent("Matéria inativa");
    // A situação aparece em texto, não só pela cor.
    expect(screen.getByText("Inativa")).toBeInTheDocument();

    const botao = screen.getByRole("button", { name: "Nova publicação" });
    expect(botao).toHaveAttribute("aria-disabled", "true");
    expect(botao).toHaveAccessibleDescription(
      "Esta matéria está inativa: novas publicações estão bloqueadas.",
    );
    // Continua alcançável pelo teclado para que a explicação seja lida.
    await usuario.tab();
    expect(botao).toHaveFocus();
  });

  test("matéria ativa não mostra a faixa de matéria inativa", async () => {
    simularApi(200, materia);
    renderizar(<PainelProfessor />);
    await screen.findByRole("heading", { level: 1, name: "Banco de Dados" });
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Nova publicação" })).not.toHaveAccessibleDescription(
      /inativa/,
    );
  });

  test("erro inesperado mostra a mensagem e permite tentar de novo", async () => {
    const fetch = simularApi(500, { codigo: "erro", mensagem: "Falha no servidor." });
    const { usuario } = renderizar(<PainelProfessor />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Falha no servidor.");
    fetch.mockResolvedValue(
      new Response(JSON.stringify(materia), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );
    await usuario.click(screen.getByRole("button", { name: "Tentar de novo" }));
    expect(
      await screen.findByRole("heading", { level: 1, name: "Banco de Dados" }),
    ).toBeInTheDocument();
  });

  test("sessão expirada oferece entrar novamente", async () => {
    simularApi(401, {
      codigo: "nao_autenticado",
      mensagem: "Sua sessão expirou. Entre novamente.",
    });
    renderizar(<PainelProfessor />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Sua sessão expirou.");
    expect(screen.getByRole("link", { name: "Entrar novamente" })).toHaveAttribute(
      "href",
      "/login",
    );
  });

  test("servidor fora do ar mostra mensagem de conexão", async () => {
    simularApiForaDoAr();
    renderizar(<PainelProfessor />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Não foi possível falar com o servidor",
    );
  });
});
