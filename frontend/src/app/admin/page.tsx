import { EstadoVazio } from "@/components/ui/estado-vazio";

export default function PaginaAdmin() {
  return (
    <div className="grid gap-4">
      <h1 className="text-xl font-semibold">Área do Administrador</h1>
      <EstadoVazio
        titulo="Cadastros e administração"
        descricao="Área base preparada para o perfil de administrador."
      />
    </div>
  );
}
