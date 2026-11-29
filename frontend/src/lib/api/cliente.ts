export const URL_DA_API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ErroApi extends Error {
  constructor(
    readonly status: number,
    readonly codigo: string,
    mensagem: string,
  ) {
    super(mensagem);
    this.name = "ErroApi";
  }
}

type CorpoDeErro = { codigo?: unknown; mensagem?: unknown };
type MetodoHttp = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

export async function requisitarApi<Resposta>(
  caminho: string,
  opcoes: { metodo?: MetodoHttp; corpo?: unknown } = {},
): Promise<Resposta> {
  const { metodo = "GET", corpo } = opcoes;
  const temCorpo = corpo !== undefined && metodo !== "GET";

  let resposta: Response;
  try {
    resposta = await fetch(`${URL_DA_API}${caminho}`, {
      method: metodo,
      headers: temCorpo ? { "Content-Type": "application/json" } : undefined,
      body: temCorpo ? JSON.stringify(corpo) : undefined,
      credentials: "include",
    });
  } catch {
    throw new ErroApi(
      0,
      "sem_conexao",
      "Não foi possível falar com o servidor. Verifique sua conexão e tente de novo.",
    );
  }

  const dados: unknown = await resposta.json().catch(() => null);
  if (!resposta.ok) {
    const erro = (dados ?? {}) as CorpoDeErro;
    throw new ErroApi(
      resposta.status,
      typeof erro.codigo === "string" ? erro.codigo : "erro_inesperado",
      typeof erro.mensagem === "string"
        ? erro.mensagem
        : "Ocorreu um erro inesperado. Tente novamente.",
    );
  }
  return dados as Resposta;
}

export function enviarParaApi<Resposta>(caminho: string, corpo: unknown): Promise<Resposta> {
  return requisitarApi<Resposta>(caminho, { metodo: "POST", corpo });
}
