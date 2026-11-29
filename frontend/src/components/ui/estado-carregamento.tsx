import { Loader2 } from "lucide-react";

export function EstadoCarregamento({ mensagem = "Carregando..." }: { mensagem?: string }) {
  return (
    <div
      role="status"
      aria-live="polite"
      className="flex flex-col items-center justify-center gap-2 py-8 text-sm text-muted-foreground"
    >
      <Loader2 className="h-5 w-5 animate-spin" aria-hidden="true" />
      <span>{mensagem}</span>
    </div>
  );
}
