import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function AcessoNegado() {
  return (
    <div className="flex flex-1 items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>403 — Acesso negado</CardTitle>
          <CardDescription>
            Seu perfil não tem permissão para visualizar este recurso.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Link href="/" className={buttonVariants()}>
            Voltar ao início
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
