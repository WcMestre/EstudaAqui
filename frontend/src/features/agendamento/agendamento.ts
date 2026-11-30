import { formatInTimeZone, fromZonedTime } from "date-fns-tz";
import { z } from "zod";

/** Todo horário informado e exibido nesta tela é o de Brasília, seja qual for o fuso do computador. */
export const FUSO_BRASILIA = "America/Sao_Paulo";

export type ModoPublicacao = "agora" | "agendar";
export type ValorPublicacao = { modo: ModoPublicacao; data: string; hora: string };
export type StatusPublicacao = "oculto" | "agendado" | "publicado";

export const PUBLICAR_AGORA: ValorPublicacao = { modo: "agora", data: "", hora: "" };

export const MSG_PASSADO = "Não é possível agendar para uma data no passado.";
export const MSG_INCOMPLETO = "Informe a data e a hora da publicação.";
export const MSG_INVALIDO = "Data ou hora inválida.";

const FORMATO_DATA = /^\d{4}-\d{2}-\d{2}$/;
const FORMATO_HORA = /^\d{2}:\d{2}$/;

/** Data de hoje em Brasília (aaaa-mm-dd), usada como mínimo do seletor de data. */
export function dataHojeEmBrasilia(agora: Date = new Date()): string {
  return formatInTimeZone(agora, FUSO_BRASILIA, "yyyy-MM-dd");
}

/** Converte "data + hora de Brasília" em instante; null se a combinação não existir. */
export function instanteDeBrasilia(data: string, hora: string): Date | null {
  if (!FORMATO_DATA.test(data) || !FORMATO_HORA.test(hora)) return null;
  const instante = fromZonedTime(`${data}T${hora}:00`, FUSO_BRASILIA);
  if (Number.isNaN(instante.getTime())) return null;
  // Recusa datas que "rolam" (ex.: 31/02 virar 03/03): o que volta tem que ser o que foi digitado.
  const deVolta = formatInTimeZone(instante, FUSO_BRASILIA, "yyyy-MM-dd'T'HH:mm");
  return deVolta === `${data}T${hora}` ? instante : null;
}

/** Mensagem de erro do seletor, ou null se estiver válido. */
export function validarAgendamento(
  valor: ValorPublicacao,
  agora: Date = new Date(),
): string | null {
  if (valor.modo === "agora") return null;
  if (!valor.data || !valor.hora) return MSG_INCOMPLETO;
  const instante = instanteDeBrasilia(valor.data, valor.hora);
  if (!instante) return MSG_INVALIDO;
  if (instante.getTime() <= agora.getTime()) return MSG_PASSADO;
  return null;
}

/**
 * Valor de `publicar_em` para enviar à API: null = publicar agora; senão o instante em
 * UTC (ISO 8601 com "Z"), que é o que o back-end guarda. Valide antes de chamar.
 */
export function valorParaApi(valor: ValorPublicacao): string | null {
  if (valor.modo === "agora") return null;
  const instante = instanteDeBrasilia(valor.data, valor.hora);
  if (!instante) throw new Error("Agendamento inválido: valide antes de enviar.");
  return instante.toISOString();
}

/** "25/12 às 09:30", sempre no horário de Brasília. */
export function formatarAgendamento(isoUtc: string): string {
  return formatInTimeZone(new Date(isoUtc), FUSO_BRASILIA, "dd/MM 'às' HH:mm");
}

/** Texto do selo mostrado ao professor. */
export function rotuloStatus(status: StatusPublicacao, publicarEm: string | null): string {
  if (status === "agendado" && publicarEm)
    return `Agendado para ${formatarAgendamento(publicarEm)}`;
  return status === "oculto" ? "Oculto" : "Publicado";
}

/** Esquema Zod para o React Hook Form: o erro aparece no campo `data`. */
export const esquemaAgendamento = z
  .object({
    modo: z.enum(["agora", "agendar"]),
    data: z.string(),
    hora: z.string(),
  })
  .superRefine((valor, contexto) => {
    const erro = validarAgendamento(valor);
    if (erro) contexto.addIssue({ code: "custom", message: erro, path: ["data"] });
  });
