"use client";

import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export function ModalConfirmacao({
  aberto,
  titulo,
  descricao,
  rotuloConfirmar = "Confirmar",
  rotuloCancelar = "Cancelar",
  destrutivo = false,
  aoConfirmar,
  aoCancelar,
  children,
}: {
  aberto: boolean;
  titulo: string;
  descricao: string;
  rotuloConfirmar?: string;
  rotuloCancelar?: string;
  destrutivo?: boolean;
  aoConfirmar: () => void;
  aoCancelar: () => void;
  children?: ReactNode;
}) {
  if (!aberto) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="modal-confirmacao-titulo"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
    >
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle id="modal-confirmacao-titulo" className="text-base">
            {titulo}
          </CardTitle>
          <CardDescription>{descricao}</CardDescription>
        </CardHeader>
        {children && <CardContent>{children}</CardContent>}
        <CardFooter className="flex justify-end gap-2">
          <Button type="button" variant="outline" onClick={aoCancelar}>
            {rotuloCancelar}
          </Button>
          <Button
            type="button"
            variant={destrutivo ? "destructive" : "default"}
            onClick={aoConfirmar}
          >
            {rotuloConfirmar}
          </Button>
        </CardFooter>
      </Card>
    </div>
  );
}
