/**
 * Testes ponta a ponta do login e do logout (issue [1.1]).
 *
 * Nada é simulado: o navegador abre as telas e a API confere a sessão no Postgres.
 * Cada teste usa um usuário só dele (ver e2e/usuarios.ts), porque a API limita as
 * tentativas de login por e-mail.
 */
import { expect, test, type Page } from "@playwright/test";

import { URL_FRONT } from "./enderecos";
import { USUARIOS } from "./usuarios";

const COOKIE_SESSAO = "estudaaqui_sessao";

async function entrar(page: Page, email: string, senha: string) {
  await page.getByLabel("E-mail").fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(senha);
  await page.getByRole("button", { name: "Entrar" }).click();
}

/** Cookie de sessão com o formato de um JWT, mas já vencido. */
function tokenVencido(): string {
  const base64 = (objeto: object) => Buffer.from(JSON.stringify(objeto)).toString("base64url");
  const venceuHa60s = Math.floor(Date.now() / 1000) - 60;
  return `${base64({ alg: "HS256", typ: "JWT" })}.${base64({ sub: "1", exp: venceuHa60s })}.assinatura`;
}

test("entrar leva à área do papel, mostra quem entrou e 'Sair' encerra a sessão", async ({
  page,
}) => {
  const { email, senha, nome } = USUARIOS.loginProfessor;

  await page.goto("/login");
  await entrar(page, email, senha);

  await expect(page).toHaveURL(/\/professor$/);
  await expect(page.getByText(nome)).toBeVisible();

  await page.getByRole("button", { name: "Sair" }).click();
  await expect(page).toHaveURL(/\/login$/);

  // Depois de sair, a tela protegida não abre nem pelo botão "voltar" do navegador.
  await page.goBack();
  await expect(page).toHaveURL(/\/login/);
  await page.goto("/professor");
  await expect(page).toHaveURL(/\/login/);
});

test("sem entrar, a tela protegida manda para o login e, depois de entrar, volta para ela", async ({
  page,
}) => {
  const { email, senha } = USUARIOS.loginAluno;

  await page.goto("/aluno");
  await expect(page).toHaveURL(/\/login\?proximo=%2Faluno$/);

  await entrar(page, email, senha);
  await expect(page).toHaveURL(/\/aluno$/);
});

test("senha errada mostra a mesma mensagem de um e-mail que não existe", async ({ page }) => {
  await page.goto("/login");
  await entrar(page, USUARIOS.loginAluno.email, "senha-errada-123");
  await expect(page.getByText("E-mail ou senha incorretos.")).toBeVisible();

  await page.getByLabel("E-mail").fill("ninguem.por.aqui@example.com");
  await page.getByRole("button", { name: "Entrar" }).click();
  await expect(page.getByText("E-mail ou senha incorretos.")).toBeVisible();
  await expect(page).toHaveURL(/\/login$/);
});

test("usuário inativado não consegue entrar", async ({ page }) => {
  const { email, senha } = USUARIOS.loginInativo;

  await page.goto("/login");
  await entrar(page, email, senha);

  await expect(page.getByText("E-mail ou senha incorretos.")).toBeVisible();
  await expect(page).toHaveURL(/\/login$/);
});

test("sessão expirada volta ao login com aviso", async ({ page, context }) => {
  await context.addCookies([{ name: COOKIE_SESSAO, value: tokenVencido(), url: URL_FRONT }]);

  await page.goto("/aluno");

  await expect(page).toHaveURL(/\/login\?aviso=sessao-expirada/);
  await expect(page.getByText("Sua sessão expirou. Entre novamente para continuar.")).toBeVisible();
});
