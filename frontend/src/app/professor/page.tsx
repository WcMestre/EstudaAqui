import { EstadoVazio } from "@/components/ui/estado-vazio";

export default function PaginaProfessor() {
  return (
    <div className="grid gap-4">
      <h1 className="text-xl font-semibold">Área do Professor</h1>
      <EstadoVazio
        titulo="Painel da matéria"
        descricao="Área base preparada para o perfil de professor."
      />
    </div>
  );
}
