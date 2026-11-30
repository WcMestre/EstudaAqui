import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { PUBLICAR_AGORA } from "./agendamento";
import { SeletorPublicacao } from "./seletor-publicacao";
import { SeloPublicacao } from "./selo-publicacao";

beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date("2026-11-20T15:00:00Z")); // 12:00 em Brasília
});
afterEach(() => vi.useRealTimers());

describe("SeletorPublicacao", () => {
  it("começa em 'Publicar agora', sem campos de data e hora", () => {
    render(<SeletorPublicacao valor={PUBLICAR_AGORA} onChange={vi.fn()} />);

    expect(screen.getByLabelText("Publicar agora")).toBeChecked();
    expect(screen.queryByLabelText("Data")).not.toBeInTheDocument();
    expect(screen.queryByLabelText("Hora")).not.toBeInTheDocument();
  });

  it("escolher 'Agendar para' avisa a mudança de modo", () => {
    const onChange = vi.fn();
    render(<SeletorPublicacao valor={PUBLICAR_AGORA} onChange={onChange} />);

    fireEvent.click(screen.getByLabelText("Agendar para"));

    expect(onChange).toHaveBeenCalledWith({ modo: "agendar", data: "", hora: "" });
  });

  it("em modo agendar mostra data e hora, avisa o fuso e limita a data a hoje", () => {
    render(
      <SeletorPublicacao valor={{ modo: "agendar", data: "", hora: "" }} onChange={vi.fn()} />,
    );

    expect(screen.getByLabelText("Agendar para")).toBeChecked();
    expect(screen.getByLabelText("Data")).toHaveAttribute("min", "2026-11-20");
    expect(screen.getByText(/Horário de Brasília/)).toBeVisible();
  });

  it("a data mínima segue o dia de Brasília (22:00 lá ainda é dia 20, mesmo com UTC no dia 21)", () => {
    vi.setSystemTime(new Date("2026-11-21T01:00:00Z"));
    render(
      <SeletorPublicacao valor={{ modo: "agendar", data: "", hora: "" }} onChange={vi.fn()} />,
    );

    expect(screen.getByLabelText("Data")).toHaveAttribute("min", "2026-11-20");
  });

  it("digitar data e hora envia o valor completo", () => {
    const onChange = vi.fn();
    render(
      <SeletorPublicacao valor={{ modo: "agendar", data: "", hora: "" }} onChange={onChange} />,
    );

    fireEvent.change(screen.getByLabelText("Data"), { target: { value: "2026-12-25" } });
    expect(onChange).toHaveBeenLastCalledWith({ modo: "agendar", data: "2026-12-25", hora: "" });

    fireEvent.change(screen.getByLabelText("Hora"), { target: { value: "09:30" } });
    expect(onChange).toHaveBeenLastCalledWith({ modo: "agendar", data: "", hora: "09:30" });
  });

  it("voltar para 'Publicar agora' esconde os campos", () => {
    const onChange = vi.fn();
    render(
      <SeletorPublicacao
        valor={{ modo: "agendar", data: "2026-12-25", hora: "09:30" }}
        onChange={onChange}
      />,
    );

    fireEvent.click(screen.getByLabelText("Publicar agora"));

    expect(onChange).toHaveBeenCalledWith({ modo: "agora", data: "2026-12-25", hora: "09:30" });
  });

  it("mostra o erro ligado ao campo de data para leitores de tela", () => {
    render(
      <SeletorPublicacao
        valor={{ modo: "agendar", data: "2026-11-19", hora: "10:00" }}
        onChange={vi.fn()}
        erro="Não é possível agendar para uma data no passado."
      />,
    );

    expect(screen.getByText("Não é possível agendar para uma data no passado.")).toBeVisible();
    expect(screen.getByLabelText("Data")).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByLabelText("Hora")).toHaveAttribute("aria-invalid", "true");
  });
});

describe("SeloPublicacao", () => {
  it("agendada mostra 'Agendado para dd/mm às hh:mm' em horário de Brasília", () => {
    render(<SeloPublicacao status="agendado" publicarEm="2026-12-25T12:30:00Z" />);

    expect(screen.getByText("Agendado para 25/12 às 09:30")).toBeVisible();
  });

  it("publicada e oculta", () => {
    render(
      <>
        <SeloPublicacao status="publicado" publicarEm={null} />
        <SeloPublicacao status="oculto" publicarEm={null} />
      </>,
    );

    expect(screen.getByText("Publicado")).toBeVisible();
    expect(screen.getByText("Oculto")).toBeVisible();
  });
});
