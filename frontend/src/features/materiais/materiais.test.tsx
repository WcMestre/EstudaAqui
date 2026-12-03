import { screen } from "@testing-library/react";
import { expect, it } from "vitest";

import { renderizar } from "@/testes/utilitarios";

import { MaterialPublicado } from "./material-publicado";
import { enderecoVideoExterno } from "./video-externo";

it("oferece visualização de PDF e download pela rota autenticada", () => {
  renderizar(
    <MaterialPublicado
      material={{
        tipo: "arquivo",
        titulo: "Leitura",
        arquivos: [{ id: 4, nome_original: "Aula.pdf", mime: "application/pdf" }],
      }}
    />,
  );
  expect(screen.getByRole("link", { name: "Visualizar Aula.pdf" })).toHaveAttribute(
    "href",
    expect.stringMatching(/\/aluno\/arquivos\/4$/),
  );
  expect(screen.getByRole("link", { name: "Baixar Aula.pdf" })).toHaveAttribute(
    "href",
    expect.stringMatching(/\/aluno\/arquivos\/4\?baixar=1$/),
  );
  expect(screen.queryByRole("button")).not.toBeInTheDocument();
});

it("exibe imagens pelo endpoint protegido e mantém o nome do anexo", () => {
  renderizar(
    <MaterialPublicado
      material={{
        tipo: "arquivo",
        titulo: "Mapa",
        arquivos: [{ id: 9, nome_original: "Mapa.png", mime: "image/png" }],
      }}
    />,
  );
  expect(screen.getByRole("img", { name: "Mapa.png" })).toHaveAttribute(
    "src",
    expect.stringMatching(/\/aluno\/arquivos\/9$/),
  );
  expect(screen.getByRole("link", { name: "Baixar Mapa.png" })).toBeVisible();
});

it("monta iframes apenas para os provedores de vídeo previstos", () => {
  const { rerender } = renderizar(
    <MaterialPublicado
      material={{
        tipo: "video",
        titulo: "Aula",
        url: "https://youtu.be/dQw4w9WgXcQ",
        arquivos: [],
      }}
    />,
  );
  expect(screen.getByTitle("Aula")).toHaveAttribute(
    "src",
    "https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ",
  );
  expect(enderecoVideoExterno("https://vimeo.com/123456")).toBe(
    "https://player.vimeo.com/video/123456",
  );
  rerender(
    <MaterialPublicado
      material={{
        tipo: "video",
        titulo: "Aula",
        url: "https://youtube.com.example.com/watch?v=dQw4w9WgXcQ",
        arquivos: [],
      }}
    />,
  );
  expect(screen.queryByTitle("Aula")).not.toBeInTheDocument();
  expect(screen.getByText("Vídeo indisponível.")).toBeVisible();
});
