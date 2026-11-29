import Link from "next/link";

import { buttonVariants } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const FUNCIONALIDADES = [
  {
    titulo: "Matérias",
    descricao: "Organize disciplinas e conteúdos acompanhados ao longo do período.",
  },
  {
    titulo: "Turmas",
    descricao: "Acompanhe grupos de estudo, professores e participação de forma simples.",
  },
  {
    titulo: "Materiais",
    descricao: "Reúna anotações, leituras e arquivos de apoio sempre à mão.",
  },
  {
    titulo: "Atividades",
    descricao: "Visualize entregas, exercícios e prazos sem perder o ritmo.",
  },
];

export default function PaginaInicial() {
  return (
    <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col justify-center gap-8">
      <section className="grid gap-3">
        <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">EstudaAqui</h1>
        <p className="max-w-xl text-sm text-muted-foreground sm:text-base">
          Espaço leve para organizar seus estudos no dia a dia, reunindo matérias, turmas, materiais
          e atividades em um só lugar.
        </p>
        <div className="flex flex-wrap gap-2 pt-1">
          <Link href="/login" className={buttonVariants()}>
            Entrar
          </Link>
        </div>
      </section>

      <section aria-label="Funcionalidades da plataforma" className="grid gap-4 sm:grid-cols-2">
        {FUNCIONALIDADES.map((item) => (
          <Card key={item.titulo} className="border-primary/15 bg-card">
            <CardHeader>
              <CardTitle className="text-base font-medium text-foreground">{item.titulo}</CardTitle>
              <CardDescription>{item.descricao}</CardDescription>
            </CardHeader>
          </Card>
        ))}
      </section>
    </div>
  );
}
