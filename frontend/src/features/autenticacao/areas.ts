export type Papel = "admin" | "professor" | "aluno";

export const AREA_POR_PAPEL: Record<Papel, string> = {
  admin: "/admin",
  professor: "/professor",
  aluno: "/aluno",
};

export const ROTULO_PAPEL: Record<Papel, string> = {
  admin: "Administrador",
  professor: "Professor",
  aluno: "Aluno",
};

/**
 * Para onde ir depois de entrar. Só volta à página que a pessoa tentou abrir se
 * ela for da própria área do papel; qualquer outra coisa (inclusive endereços
 * externos como "//site.com") cai na área do papel.
 */
export function destinoAposLogin(proximo: string | null, papel: Papel): string {
  const area = AREA_POR_PAPEL[papel];
  const ehDaPropriaArea =
    proximo !== null &&
    proximo.startsWith("/") &&
    !proximo.startsWith("//") &&
    (proximo === area || proximo.startsWith(`${area}/`));
  return ehDaPropriaArea ? proximo : area;
}
