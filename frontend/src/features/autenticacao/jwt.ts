/**
 * Lê só a data de expiração do JWT, SEM verificar a assinatura. Serve apenas para o
 * proxy redirecionar com o aviso certo; quem valida o token de verdade é o back-end,
 * em toda requisição à API.
 */
export function tokenExpirado(token: string, agoraMs: number = Date.now()): boolean {
  try {
    const parte = token.split(".")[1];
    if (!parte) return true;
    const base64 = parte.replace(/-/g, "+").replace(/_/g, "/");
    const json = atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, "="));
    const { exp } = JSON.parse(json) as { exp?: unknown };
    return typeof exp !== "number" || exp * 1000 <= agoraMs;
  } catch {
    return true;
  }
}
