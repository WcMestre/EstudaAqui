import { screen, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { corpoEnviado, renderizar } from "@/testes/utilitarios";

import { FormularioProfessor } from "./formulario-professor";
import { FormularioTrocaInicial } from "./formulario-troca-inicial";
import { ListaProfessores } from "./lista-professores";

it("envia a senha provisória apenas no cadastro", async () => {
  const salvar = vi.fn().mockResolvedValue(undefined);
  const { usuario } = renderizar(<FormularioProfessor salvar={salvar} />);
  await usuario.type(screen.getByLabelText("Nome"), "  Joana  ");
  await usuario.type(screen.getByLabelText("E-mail"), "joana@example.com");
  await usuario.type(screen.getByLabelText("Senha provisória"), "senha inicial");
  await usuario.click(screen.getByRole("button", { name: "Salvar" }));
  expect(salvar).toHaveBeenCalledWith(
    { nome: "Joana", email: "joana@example.com" },
    "senha inicial",
  );
});

it("pede confirmação antes de inativar um professor", async () => {
  const professor = { id: 7, nome: "Joana", email: "joana@example.com", ativo: true };
  const fetch = vi
    .spyOn(globalThis, "fetch")
    .mockImplementation(async (_url, opcoes) =>
      Response.json(
        opcoes?.method === "PATCH"
          ? { ...professor, ativo: false }
          : { itens: [professor], total: 21, pagina: 1, tamanho: 20 },
      ),
    );
  const { usuario } = renderizar(<ListaProfessores />);
  await usuario.click(await screen.findByRole("button", { name: "Inativar" }));
  expect(fetch).toHaveBeenCalledTimes(1);
  const dialogo = screen.getByRole("dialog", { name: "Inativar professor" });
  expect(within(dialogo).getByText("Inativar Joana?")).toBeVisible();
  await usuario.click(within(dialogo).getByRole("button", { name: "Confirmar" }));
  expect(fetch.mock.calls[1][0]).toContain("/7/ativo");
  expect(corpoEnviado(fetch, 1)).toEqual({ ativo: false });
  expect(await screen.findByRole("button", { name: "Próxima" })).toBeEnabled();
});

it("exige confirmação coerente na troca e oferece novo login após sucesso", async () => {
  const fetch = vi
    .spyOn(globalThis, "fetch")
    .mockResolvedValue(new Response(null, { status: 204 }));
  const { usuario } = renderizar(<FormularioTrocaInicial />);
  await usuario.type(screen.getByLabelText("Senha provisória"), "senha antiga");
  await usuario.type(screen.getByLabelText("Nova senha", { exact: true }), "senha nova");
  await usuario.type(screen.getByLabelText("Confirme a nova senha"), "senha errada");
  await usuario.click(screen.getByRole("button", { name: "Trocar senha" }));
  expect(screen.getByRole("alert")).toHaveTextContent("não conferem");
  expect(fetch).not.toHaveBeenCalled();
  await usuario.clear(screen.getByLabelText("Confirme a nova senha"));
  await usuario.type(screen.getByLabelText("Confirme a nova senha"), "senha nova");
  await usuario.click(screen.getByRole("button", { name: "Trocar senha" }));
  expect(await screen.findByRole("link", { name: "Entrar com a nova senha" })).toHaveAttribute(
    "href",
    "/login",
  );
});
