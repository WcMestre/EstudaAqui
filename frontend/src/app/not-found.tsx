import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function NaoEncontrado() {
  return (
    <div className="flex flex-1 items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>404 — Página não encontrada</CardTitle>
          <CardDescription>
            O endereço que você tentou acessar não existe ou foi movido.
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
