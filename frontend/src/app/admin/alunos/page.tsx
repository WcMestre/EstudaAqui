import { CadastroAlunos } from "@/features/alunos/cadastro-alunos";

export default function PaginaAlunos() {
  return (
    <main className="mx-auto max-w-4xl p-6">
      <h1 className="mb-6 text-3xl font-bold">Alunos</h1>
      <CadastroAlunos />
    </main>
  );
}
