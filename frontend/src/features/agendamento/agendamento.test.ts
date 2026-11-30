import { describe, expect, it } from "vitest";

import {
  MSG_INCOMPLETO,
  MSG_INVALIDO,
  MSG_PASSADO,
  PUBLICAR_AGORA,
  dataHojeEmBrasilia,
  esquemaAgendamento,
  formatarAgendamento,
  instanteDeBrasilia,
  rotuloStatus,
  validarAgendamento,
  valorParaApi,
  type ValorPublicacao,
} from "./agendamento";

// 20/11/2026 12:00 em Brasília = 15:00 UTC
const AGORA = new Date("2026-11-20T15:00:00Z");
const agendar = (data: string, hora: string): ValorPublicacao => ({ modo: "agendar", data, hora });

describe("conversão Brasília <-> UTC (não depende do fuso do computador)", () => {
  it("09:30 em Brasília é 12:30 em UTC", () => {
    expect(valorParaApi(agendar("2026-12-25", "09:30"))).toBe("2026-12-25T12:30:00.000Z");
  });

  it("mostra em Brasília, inclusive quando o UTC já virou o dia", () => {
    expect(formatarAgendamento("2026-12-25T12:30:00Z")).toBe("25/12 às 09:30");
    expect(formatarAgendamento("2026-12-26T02:30:00Z")).toBe("25/12 às 23:30");
  });

  it("ida e volta: o que a pessoa digita é o que ela vê depois", () => {
    const iso = valorParaApi(agendar("2027-03-05", "07:05"))!;
    expect(formatarAgendamento(iso)).toBe("05/03 às 07:05");
  });

  it("'hoje' é o dia de Brasília, não o do UTC", () => {
    expect(dataHojeEmBrasilia(new Date("2026-11-21T01:00:00Z"))).toBe("2026-11-20"); // 22:00 lá
    expect(dataHojeEmBrasilia(new Date("2026-11-21T03:00:00Z"))).toBe("2026-11-21"); // 00:00 lá
  });
});

describe("valorParaApi", () => {
  it("'Publicar agora' envia null, ignorando o que sobrou nos campos", () => {
    expect(valorParaApi(PUBLICAR_AGORA)).toBeNull();
    expect(valorParaApi({ modo: "agora", data: "2026-12-25", hora: "09:30" })).toBeNull();
  });

  it("recusa montar o valor de um agendamento inválido", () => {
    expect(() => valorParaApi(agendar("", ""))).toThrow();
  });
});

describe("validarAgendamento", () => {
  it("'Publicar agora' é sempre válido", () => {
    expect(validarAgendamento(PUBLICAR_AGORA, AGORA)).toBeNull();
  });

  it("exige data e hora", () => {
    expect(validarAgendamento(agendar("", ""), AGORA)).toBe(MSG_INCOMPLETO);
    expect(validarAgendamento(agendar("2026-12-25", ""), AGORA)).toBe(MSG_INCOMPLETO);
    expect(validarAgendamento(agendar("", "09:30"), AGORA)).toBe(MSG_INCOMPLETO);
  });

  it("não permite o passado", () => {
    expect(validarAgendamento(agendar("2026-11-20", "11:59"), AGORA)).toBe(MSG_PASSADO);
    expect(validarAgendamento(agendar("2025-01-01", "08:00"), AGORA)).toBe(MSG_PASSADO);
  });

  it("o horário exato de agora já conta como passado; um minuto depois é aceito", () => {
    expect(validarAgendamento(agendar("2026-11-20", "12:00"), AGORA)).toBe(MSG_PASSADO);
    expect(validarAgendamento(agendar("2026-11-20", "12:01"), AGORA)).toBeNull();
  });

  it("compara em Brasília: 22:00 do dia 20 lá já é dia 21 em UTC", () => {
    const agora = new Date("2026-11-21T01:00:00Z"); // 20/11 22:00 em Brasília
    expect(validarAgendamento(agendar("2026-11-20", "23:00"), agora)).toBeNull();
    expect(validarAgendamento(agendar("2026-11-20", "21:00"), agora)).toBe(MSG_PASSADO);
  });

  it("recusa datas que não existem", () => {
    expect(validarAgendamento(agendar("2026-02-31", "10:00"), AGORA)).toBe(MSG_INVALIDO);
    expect(validarAgendamento(agendar("2026-12-25", "25:99"), AGORA)).toBe(MSG_INVALIDO);
    expect(instanteDeBrasilia("lixo", "10:00")).toBeNull();
  });
});

describe("rotuloStatus", () => {
  it("mostra 'Agendado para dd/mm às hh:mm' no horário de Brasília", () => {
    expect(rotuloStatus("agendado", "2026-12-25T12:30:00Z")).toBe("Agendado para 25/12 às 09:30");
  });

  it("publicado e oculto", () => {
    expect(rotuloStatus("publicado", null)).toBe("Publicado");
    expect(rotuloStatus("oculto", "2026-12-25T12:30:00Z")).toBe("Oculto");
  });
});

describe("esquemaAgendamento (Zod)", () => {
  it("aceita publicar agora", () => {
    expect(esquemaAgendamento.safeParse(PUBLICAR_AGORA).success).toBe(true);
  });

  it("aponta o erro no campo data quando o agendamento está incompleto", () => {
    const resultado = esquemaAgendamento.safeParse(agendar("", ""));
    expect(resultado.success).toBe(false);
    if (!resultado.success) {
      expect(resultado.error.issues[0].path).toEqual(["data"]);
      expect(resultado.error.issues[0].message).toBe(MSG_INCOMPLETO);
    }
  });

  it("recusa data no passado", () => {
    expect(esquemaAgendamento.safeParse(agendar("2020-01-01", "10:00")).success).toBe(false);
  });
});
