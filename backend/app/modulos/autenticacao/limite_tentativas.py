"""Limite de tentativas de login (issue [1.1]).

Duas janelas deslizantes de 60 segundos, guardadas em memória:
- por IP (folgado): barra quem martela o login de uma mesma rede;
- por e-mail (rígido): barra quem tenta adivinhar a senha de uma conta.

Toda tentativa conta, acertando a senha ou não. Em memória vale para uma única
instância do servidor; com várias seria preciso um armazenamento compartilhado
(ex.: Redis). Atrás de um proxy reverso, `request.client.host` é o IP do proxy:
nesse caso configure o servidor para repassar o IP real do cliente.
"""

import time
from collections import defaultdict, deque

from app.config import configuracoes
from app.erros import ErroAPI

JANELA_SEGUNDOS = 60


class LimitePorChave:
    def __init__(self, maximo: int, janela_segundos: int = JANELA_SEGUNDOS) -> None:
        self.maximo = maximo
        self.janela = janela_segundos
        self._tentativas: dict[str, deque[float]] = defaultdict(deque)

    def excedeu(self, chave: str) -> bool:
        """Registra uma tentativa e informa se a chave passou do limite."""
        agora = time.monotonic()
        fila = self._tentativas[chave]
        while fila and agora - fila[0] > self.janela:
            fila.popleft()
        if len(fila) >= self.maximo:
            return True
        fila.append(agora)
        return False

    def reiniciar(self) -> None:
        self._tentativas.clear()


_por_ip = LimitePorChave(configuracoes.login_limite_ip_por_minuto)
_por_email = LimitePorChave(configuracoes.login_limite_email_por_minuto)


def verificar_limite_de_login(ip: str, email: str) -> None:
    """Levanta 429 se o IP ou o e-mail passaram do limite de tentativas."""
    if _por_ip.excedeu(ip) or _por_email.excedeu(email.strip().lower()):
        raise ErroAPI(
            429,
            "muitas_tentativas",
            "Muitas tentativas de login. Aguarde um minuto e tente novamente.",
        )


def reiniciar_limites() -> None:
    """Zera os contadores (usado pelos testes)."""
    _por_ip.reiniciar()
    _por_email.reiniciar()
