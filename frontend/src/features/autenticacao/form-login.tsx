"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { CampoFormulario } from "@/components/campo-formulario";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button, buttonVariants } from "@/components/ui/button";

import { entrar } from "./api";
import { destinoAposLogin } from "./areas";
import { CHAVE_USUARIO_ATUAL } from "./constantes";

const esquemaLogin = z.object({
  email: z
    .string()
    .trim()
    .pipe(z.email({ error: "Informe um e-mail válido." })),
  senha: z.string().min(1, { error: "Informe sua senha." }),
});
type DadosLogin = z.infer<typeof esquemaLogin>;

export function FormLogin() {
  const router = useRouter();
  const parametros = useSearchParams();
  const clienteQuery = useQueryClient();
  const [mostrarSenha, setMostrarSenha] = useState(false);

  const formulario = useForm<DadosLogin>({
    resolver: zodResolver(esquemaLogin),
    defaultValues: { email: "", senha: "" },
  });
  const login = useMutation({
    mutationFn: entrar,
    onSuccess: (usuario) => {
      // Já deixa "quem está logado" pronto para o cabeçalho, sem esperar outra chamada.
      clienteQuery.setQueryData(CHAVE_USUARIO_ATUAL, usuario);
      router.replace(destinoAposLogin(parametros.get("proximo"), usuario.papel));
    },
  });

  const sessaoExpirada = parametros.get("aviso") === "sessao-expirada";
  const ocupado = login.isPending || login.isSuccess; // isSuccess: até a navegação terminar
  const erros = formulario.formState.errors;

  return (
    <form
      noValidate
      className="grid gap-4"
      onSubmit={formulario.handleSubmit((dados) => login.mutate(dados))}
    >
      {sessaoExpirada && !login.isError && (
        <Alert>
          <AlertDescription>Sua sessão expirou. Entre novamente para continuar.</AlertDescription>
        </Alert>
      )}

      <CampoFormulario
        id="email"
        rotulo="E-mail"
        type="email"
        autoComplete="email"
        erro={erros.email?.message}
        {...formulario.register("email")}
      />
      <CampoFormulario
        id="senha"
        rotulo="Senha"
        type={mostrarSenha ? "text" : "password"}
        autoComplete="current-password"
        erro={erros.senha?.message}
        acessorio={
          <Button type="button" variant="outline" onClick={() => setMostrarSenha((v) => !v)}>
            {mostrarSenha ? "Ocultar" : "Mostrar"}
          </Button>
        }
        {...formulario.register("senha")}
      />

      {login.isError && (
        <Alert variant="destructive">
          <AlertDescription>{login.error.message}</AlertDescription>
        </Alert>
      )}

      <Button type="submit" disabled={ocupado}>
        {ocupado ? "Entrando..." : "Entrar"}
      </Button>
      <Link href="/esqueci-senha" className={buttonVariants({ variant: "link" })}>
        Esqueci minha senha
      </Link>
    </form>
  );
}
