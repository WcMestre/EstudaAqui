"use client";

import Link from "next/link";
import { type FormEvent, useState } from "react";

import { CampoFormulario } from "@/components/campo-formulario";
import { Button } from "@/components/ui/button";
import {
  esquemaRedefinirSenha,
  TAMANHO_MAXIMO_SENHA,
  TAMANHO_MINIMO_SENHA,
} from "@/features/recuperacao-senha/esquemas";
import { consultarApi } from "@/lib/api/cliente";

// Montar após /auth/eu confirmar a pendência. O servidor verifica a senha
// atual e limpa o cookie ao concluir, então a ação seguinte é um novo login.
export function FormularioTrocaInicial() {
  const [estado, definirEstado] = useState<"pronto" | "enviando" | "concluido">("pronto");
  const [erro, definirErro] = useState("");

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const campos = new FormData(evento.currentTarget);
    const senhaAtual = String(campos.get("senha_atual"));
    const dados = esquemaRedefinirSenha.safeParse({
      novaSenha: campos.get("nova_senha"),
      confirmacao: campos.get("confirmacao"),
    });
    if (!dados.success || senhaAtual === dados.data.novaSenha) {
      definirErro(
        dados.success
          ? "Escolha uma senha diferente da provisória."
          : dados.error.issues[0].message,
      );
      return;
    }
    definirEstado("enviando");
    definirErro("");
    try {
      await consultarApi("/api/v1/auth/trocar-senha-inicial", "POST", {
        senha_atual: senhaAtual,
        nova_senha: dados.data.novaSenha,
      });
      definirEstado("concluido");
    } catch (falha) {
      definirErro(falha instanceof Error ? falha.message : "Não foi possível trocar a senha.");
      definirEstado("pronto");
    }
  }

  if (estado === "concluido")
    return (
      <p>
        Senha alterada. <Link href="/login">Entrar com a nova senha</Link>
      </p>
    );
  return (
    <form className="grid gap-4" onSubmit={enviar}>
      <CampoFormulario
        id="senha_atual"
        name="senha_atual"
        rotulo="Senha provisória"
        type="password"
        autoComplete="current-password"
        required
      />
      <CampoFormulario
        id="nova_senha"
        name="nova_senha"
        rotulo="Nova senha"
        type="password"
        autoComplete="new-password"
        minLength={TAMANHO_MINIMO_SENHA}
        maxLength={TAMANHO_MAXIMO_SENHA}
        required
      />
      <CampoFormulario
        id="confirmacao"
        name="confirmacao"
        rotulo="Confirme a nova senha"
        type="password"
        autoComplete="new-password"
        required
      />
      {erro && <p role="alert">{erro}</p>}
      <Button type="submit" disabled={estado === "enviando"}>
        Trocar senha
      </Button>
    </form>
  );
}
