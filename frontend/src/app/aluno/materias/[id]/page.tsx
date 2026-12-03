import { Suspense } from "react";

import { PainelMateria } from "@/features/painel-aluno/painel-materia";

async function Conteudo({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^[1-9]\d*$/.test(id) || !Number.isSafeInteger(Number(id))) {
    return <p>Matéria não encontrada.</p>;
  }
  return <PainelMateria materiaId={id} />;
}

export default function PaginaMateria({ params }: { params: Promise<{ id: string }> }) {
  return (
    <main className="mx-auto max-w-4xl p-6">
      <Suspense fallback={<p>Carregando matéria…</p>}>
        <Conteudo params={params} />
      </Suspense>
    </main>
  );
}
