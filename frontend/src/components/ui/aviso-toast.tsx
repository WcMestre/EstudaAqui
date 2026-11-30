"use client";

import { useEffect } from "react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

export type Aviso = {
  id: string;
  titulo: string;
  descricao?: string;
  variante?: "default" | "destructive";
};

export function AvisoToast({
  aviso,
  aoFechar,
  duracaoMs = 4000,
}: {
  aviso: Aviso | null;
  aoFechar: () => void;
  duracaoMs?: number;
}) {
  useEffect(() => {
    if (!aviso) return;
    const timer = window.setTimeout(aoFechar, duracaoMs);
    return () => window.clearTimeout(timer);
  }, [aviso, aoFechar, duracaoMs]);

  if (!aviso) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed right-4 bottom-4 z-50 w-[calc(100vw-2rem)] max-w-sm"
    >
      <Alert variant={aviso.variante === "destructive" ? "destructive" : "default"}>
        <div className="flex items-start justify-between gap-3">
          <div className="grid gap-1">
            <AlertTitle>{aviso.titulo}</AlertTitle>
            {aviso.descricao && <AlertDescription>{aviso.descricao}</AlertDescription>}
          </div>
          <Button type="button" variant="ghost" size="sm" onClick={aoFechar}>
            Fechar
          </Button>
        </div>
      </Alert>
    </div>
  );
}
