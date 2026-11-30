/** Usuários cadastrados no banco e2e antes dos testes. Um por teste. */
export const USUARIOS = {
  fluxoCompleto: {
    nome: "Aluna Fluxo Completo",
    email: "e2e.fluxo@example.com",
    senha: "SenhaAntiga123",
  },
  linkJaUsado: {
    nome: "Aluno Link Usado",
    email: "e2e.usado@example.com",
    senha: "SenhaAntiga123",
  },
  // Issue [1.1]: um por papel e um inativado.
  loginProfessor: {
    nome: "Paulo Professor",
    email: "e2e.professor@example.com",
    senha: "SenhaDoProfessor1",
    papel: "professor",
  },
  loginAluno: {
    nome: "Alice Aluna",
    email: "e2e.aluno@example.com",
    senha: "SenhaDaAluna123",
    papel: "aluno",
  },
  loginInativo: {
    nome: "Ivo Inativo",
    email: "e2e.inativo@example.com",
    senha: "SenhaDoInativo1",
    papel: "aluno",
    ativo: false,
  },
} as const;
