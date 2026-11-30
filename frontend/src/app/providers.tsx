// PROVISÓRIO: substituir pela implementação da issue [0.3]
"use client";

import { MutationCache, QueryCache, QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";

import { tratarErroDeSessao } from "@/features/autenticacao/tratar-sessao";

export function Providers({ children }: { children: ReactNode }) {
  // useState garante um único QueryClient por aba do navegador.
  const [cliente] = useState(
    () =>
      new QueryClient({
        // Sessão expirada em qualquer chamada volta ao login com aviso (issue [1.1]).
        queryCache: new QueryCache({ onError: tratarErroDeSessao }),
        mutationCache: new MutationCache({ onError: tratarErroDeSessao }),
        defaultOptions: { mutations: { retry: false } },
      }),
  );
  return <QueryClientProvider client={cliente}>{children}</QueryClientProvider>;
}
