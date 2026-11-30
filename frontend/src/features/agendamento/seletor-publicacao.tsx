"use client";

import { useId, useSyncExternalStore } from "react";

import { CampoFormulario } from "@/components/campo-formulario";

import { dataHojeEmBrasilia, type ValorPublicacao } from "./agendamento";

type Props = {
  valor: ValorPublicacao;
  onChange: (valor: ValorPublicacao) => void;
  /** Mensagem de erro (de `validarAgendamento` ou do Zod). */
  erro?: string;
};

const semAssinatura = () => () => {};

/** Opção "Publicar agora" ou "Agendar para" (data e hora) dos formulários de publicação. */
export function SeletorPublicacao({ valor, onChange, erro }: Props) {
  const id = useId();
  const agendando = valor.modo === "agendar";
  // A data de "hoje" só existe no navegador: evita diferença entre servidor e tela.
  const hoje = useSyncExternalStore(
    semAssinatura,
    () => dataHojeEmBrasilia(),
    () => undefined,
  );

  return (
    <fieldset className="grid gap-3 rounded-lg border p-4">
      <legend className="px-1 text-sm font-medium">Publicação</legend>

      <label className="flex items-center gap-2 text-sm">
        <input
          type="radio"
          name={`${id}-modo`}
          checked={!agendando}
          onChange={() => onChange({ ...valor, modo: "agora" })}
        />
        Publicar agora
      </label>
      <label className="flex items-center gap-2 text-sm">
        <input
          type="radio"
          name={`${id}-modo`}
          checked={agendando}
          onChange={() => onChange({ ...valor, modo: "agendar" })}
        />
        Agendar para
      </label>

      {agendando && (
        <div className="grid gap-2 pl-6">
          <div className="grid gap-3 sm:grid-cols-2">
            <CampoFormulario
              id={`${id}-data`}
              rotulo="Data"
              type="date"
              min={hoje}
              value={valor.data}
              erro={erro}
              onChange={(evento) => onChange({ ...valor, data: evento.target.value })}
            />
            <CampoFormulario
              id={`${id}-hora`}
              rotulo="Hora"
              type="time"
              value={valor.hora}
              aria-invalid={erro ? true : undefined}
              onChange={(evento) => onChange({ ...valor, hora: evento.target.value })}
            />
          </div>
          <p className="text-sm text-muted-foreground">
            Horário de Brasília. Os alunos passam a ver o conteúdo nesse momento, sem nenhuma ação
            sua.
          </p>
        </div>
      )}
    </fieldset>
  );
}
