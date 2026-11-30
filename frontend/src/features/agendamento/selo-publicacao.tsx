import { cn } from "cn";

import { rotuloStatus, type StatusPublicacao } from "./agendamento";

const ESTILO_POR_STATUS: Record<StatusPublicacao, string> = {
  agendado: "bg-amber-100 text-amber-900 dark:bg-amber-950 dark:text-amber-200",
  publicado: "bg-primary/12 text-primary",
  oculto: "bg-muted text-muted-foreground",
};

/** Selo da listagem do professor: "Agendado para dd/mm às hh:mm", "Publicado" ou "Oculto". */
export function SeloPublicacao({
  status,
  publicarEm,
}: {
  status: StatusPublicacao;
  publicarEm: string | null;
}) {
  return (
    <span
      className={cn(
        "inline-block rounded-full px-2.5 py-0.5 text-xs font-medium",
        ESTILO_POR_STATUS[status],
      )}
    >
      {rotuloStatus(status, publicarEm)}
    </span>
  );
}
