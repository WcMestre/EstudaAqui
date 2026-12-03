"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { useId, useRef, useState } from "react";

import { Button } from "@/components/ui/button";

export type DestinoAluno = { rotulo: string; caminho: string };

type Props = {
  destinos: readonly DestinoAluno[];
  caminhoAtual: string;
};

// Quem implementa os painéis (#22/#23/#25/#26) fornece as rotas que já
// existem. O componente só resolve a apresentação e o estado do menu.
// A proteção da área e dos dados continua no layout e na API autenticada.
export function NavegacaoAluno({ destinos, caminhoAtual }: Props) {
  const [aberto, definirAberto] = useState(false);
  const id = useId();
  const botao = useRef<HTMLButtonElement>(null);

  return (
    <div
      onKeyDown={(evento) => {
        if (evento.key === "Escape" && aberto) {
          definirAberto(false);
          botao.current?.focus();
        }
      }}
    >
      <Button
        ref={botao}
        type="button"
        variant="outline"
        className="min-h-11 min-w-11 md:hidden"
        aria-expanded={aberto}
        aria-controls={id}
        onClick={() => definirAberto(!aberto)}
      >
        {aberto ? <X aria-hidden="true" /> : <Menu aria-hidden="true" />}
        {aberto ? "Fechar menu" : "Abrir menu"}
      </Button>
      <nav id={id} aria-label="Navegação do aluno" className={aberto ? "block" : "hidden md:block"}>
        <ul className="grid gap-1">
          {destinos.map(({ rotulo, caminho }) => (
            <li key={caminho}>
              <Link
                href={caminho}
                aria-current={caminho === caminhoAtual ? "page" : undefined}
                className="flex min-h-11 min-w-11 items-center rounded-md px-3 break-words hover:bg-muted focus-visible:outline-2 focus-visible:outline-ring aria-[current=page]:bg-muted aria-[current=page]:font-semibold"
                onClick={() => definirAberto(false)}
              >
                {rotulo}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
}
