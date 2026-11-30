"use client";

import { useMutation } from "@tanstack/react-query";
import Link from "next/link";

import { Button, buttonVariants } from "@/components/ui/button";
import { irPara } from "@/lib/navegacao";

import { sair } from "./api";
import { ROTULO_PAPEL } from "./areas";
import { useUsuarioAtual } from "./use-usuario-atual";

/** Canto direito do cabeçalho: "Entrar" para visitantes; nome e "Sair" para quem entrou. */
export function AcaoUsuario() {
  const { usuario, carregando } = useUsuarioAtual();
  const saida = useMutation({
    mutationFn: sair,
    // Navegação completa: descarta o estado da sessão e o cache das telas protegidas.
    onSuccess: () => irPara("/login"),
  });

  if (carregando) return <span aria-hidden className="h-7 w-16" />;

  if (!usuario) {
    return (
      <Link href="/login" className={buttonVariants({ size: "sm" })}>
        Entrar
      </Link>
    );
  }

  return (
    <div className="flex items-center gap-3 text-sm">
      <span className="hidden sm:inline">
        {usuario.nome}{" "}
        <span className="text-muted-foreground">({ROTULO_PAPEL[usuario.papel]})</span>
      </span>
      <Button
        type="button"
        variant="outline"
        size="sm"
        disabled={saida.isPending || saida.isSuccess}
        onClick={() => saida.mutate()}
      >
        Sair
      </Button>
      {saida.isError && (
        <span role="alert" className="text-xs text-destructive">
          Não foi possível sair. Tente de novo.
        </span>
      )}
    </div>
  );
}
