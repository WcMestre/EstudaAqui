import { requisitarApi } from "@/lib/api/cliente";

export type RespostaSaude = { status?: string; ambiente?: string };

export function consultarSaudeApi() {
  return requisitarApi<RespostaSaude>("/api/v1/saude");
}
