import { BuscaConteudo } from "@/features/painel-aluno/busca-conteudo";

export default function PainelAluno() {
  return (
    <main className="mx-auto max-w-4xl space-y-4 p-6">
      <h1 className="text-3xl font-bold">Painel do aluno</h1>
      <BuscaConteudo />
    </main>
  );
}
