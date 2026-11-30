import { EstadoVazio } from "@/components/ui/estado-vazio";

export default function PaginaAluno() {
  return (
    <div className="grid gap-4">
      <h1 className="text-xl font-semibold">Área do Aluno</h1>
      <EstadoVazio
        titulo="Minhas matérias"
        descricao="Área base preparada para o perfil de aluno."
      />
    </div>
  );
}
