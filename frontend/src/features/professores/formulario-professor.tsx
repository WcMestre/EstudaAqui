"use client";

import { type FormEvent, useState } from "react";

import { CampoFormulario } from "@/components/campo-formulario";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { TAMANHO_MAXIMO_SENHA, TAMANHO_MINIMO_SENHA } from "@/features/recuperacao-senha/esquemas";

import type { DadosProfessor, Professor } from "./api";

type Props = {
  professor?: Professor;
  salvar: (dados: DadosProfessor, senha?: string) => Promise<unknown>;
};

export function FormularioProfessor({ professor, salvar }: Props) {
  const [erro, definirErro] = useState("");
  const [salvando, definirSalvando] = useState(false);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const campos = new FormData(evento.currentTarget);
    const nome = String(campos.get("nome")).trim();
    const email = String(campos.get("email")).trim();
    const senha = professor ? undefined : String(campos.get("senha_provisoria"));
    if (!nome) {
      definirErro("Informe o nome do professor.");
      return;
    }
    definirSalvando(true);
    definirErro("");
    try {
      await salvar({ nome, email }, senha);
    } catch (falha) {
      definirErro(falha instanceof Error ? falha.message : "Não foi possível salvar o professor.");
    } finally {
      definirSalvando(false);
    }
  }

  return (
    <form className="grid gap-4" onSubmit={enviar}>
      <CampoFormulario
        id="nome-professor"
        name="nome"
        rotulo="Nome"
        defaultValue={professor?.nome}
        maxLength={150}
        required
      />
      <CampoFormulario
        id="email-professor"
        name="email"
        rotulo="E-mail"
        type="email"
        defaultValue={professor?.email}
        maxLength={254}
        required
      />
      {!professor && (
        <CampoFormulario
          id="senha-professor"
          name="senha_provisoria"
          rotulo="Senha provisória"
          type="password"
          autoComplete="new-password"
          minLength={TAMANHO_MINIMO_SENHA}
          maxLength={TAMANHO_MAXIMO_SENHA}
          required
        />
      )}
      {erro && (
        <Alert variant="destructive">
          <AlertDescription>{erro}</AlertDescription>
        </Alert>
      )}
      <Button type="submit" disabled={salvando}>
        {salvando ? "Salvando…" : "Salvar"}
      </Button>
    </form>
  );
}
