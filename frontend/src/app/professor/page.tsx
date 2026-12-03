import type { Metadata } from "next";

import { PainelProfessor } from "@/features/painel-professor/painel-professor";

export const metadata: Metadata = { title: "Minha matéria" };

export default function PaginaProfessor() {
  return <PainelProfessor />;
}
