"use client";

import { useEffect, useId, useRef, useState, type ReactNode } from "react";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { SelectNativo } from "@/components/ui/select-nativo";

import { SITUACOES, type Filtros, type Situacao } from "./parametros";

const ATRASO_DA_BUSCA_MS = 300;

type Props = {
  filtros: Filtros;
  /** Normalmente o `atualizar` de useFiltrosUrl. */
  aoMudar: (mudanca: { busca?: string; ativo?: Situacao }) => void;
  placeholder?: string;
  /** Filtros próprios da tela (ex.: lista de turmas em Alunos). */
  children?: ReactNode;
};

/** Barra única de busca + situação, usada nas quatro listagens do administrador. */
export function BarraFiltros({
  filtros,
  aoMudar,
  placeholder = "Buscar por nome",
  children,
}: Props) {
  const id = useId();
  const [texto, setTexto] = useState(filtros.busca);
  const [buscaDaUrl, setBuscaDaUrl] = useState(filtros.busca);
  const temporizador = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const aoMudarAtual = useRef(aoMudar);

  useEffect(() => {
    aoMudarAtual.current = aoMudar; // o temporizador sempre chama a versão mais recente
  });
  useEffect(() => () => clearTimeout(temporizador.current), []);

  // A URL mudou por fora (ex.: botão "voltar"): o campo acompanha, a menos que a pessoa
  // tenha digitado algo que ainda não foi enviado (aí o que ela digitou vale).
  if (filtros.busca !== buscaDaUrl) {
    setBuscaDaUrl(filtros.busca);
    if (texto.trim() === buscaDaUrl.trim()) setTexto(filtros.busca);
  }

  function aoDigitar(valor: string) {
    setTexto(valor);
    clearTimeout(temporizador.current);
    // Só busca depois de 300 ms sem digitar.
    temporizador.current = setTimeout(
      () => aoMudarAtual.current({ busca: valor }),
      ATRASO_DA_BUSCA_MS,
    );
  }

  return (
    <div role="search" className="flex flex-wrap items-end gap-3">
      <div className="grid min-w-56 flex-1 gap-2">
        <Label htmlFor={`${id}-busca`}>Buscar</Label>
        <Input
          id={`${id}-busca`}
          type="search"
          autoComplete="off"
          value={texto}
          placeholder={placeholder}
          onChange={(evento) => aoDigitar(evento.target.value)}
        />
      </div>

      <div className="grid gap-2">
        <Label htmlFor={`${id}-situacao`}>Situação</Label>
        <SelectNativo
          id={`${id}-situacao`}
          value={filtros.ativo}
          onChange={(evento) => aoMudar({ ativo: evento.target.value as Situacao })}
        >
          {SITUACOES.map((situacao) => (
            <option key={situacao.valor} value={situacao.valor}>
              {situacao.rotulo}
            </option>
          ))}
        </SelectNativo>
      </div>

      {children}
    </div>
  );
}
