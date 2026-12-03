import { CadastroMaterias } from "@/features/materias/cadastro-materias";

export default function PaginaMaterias() {
  return (
    <main className="mx-auto max-w-4xl p-6">
      <h1 className="mb-6 text-3xl font-bold">Matérias</h1>
      <CadastroMaterias />
    </main>
  );
}
