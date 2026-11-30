import type { Metadata } from "next";
import { Suspense } from "react";

import { CartaoAutenticacao } from "@/components/cartao-autenticacao";
import { FormLogin } from "@/features/autenticacao/form-login";

export const metadata: Metadata = { title: "Entrar" };

export default function PaginaLogin() {
  return (
    <CartaoAutenticacao titulo="Entrar" descricao="Use seu e-mail e sua senha.">
      {/* O formulário lê ?proximo e ?aviso da URL; com cacheComponents isso exige Suspense. */}
      <Suspense>
        <FormLogin />
      </Suspense>
    </CartaoAutenticacao>
  );
}
