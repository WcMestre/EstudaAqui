"""Configuração da API, lida de variáveis de ambiente (ou do arquivo .env).

Nenhum valor secreto tem padrão aqui: se faltar, a API nem sobe. Assim um
segredo de exemplo nunca vai parar em produção por esquecimento.

As variáveis ADMIN_* são usadas só pelo seed (`python -m app.seed`) e por isso
são opcionais: a API sobe normalmente sem elas.
"""

from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PASTA_RAIZ = Path(__file__).resolve().parents[2]


class Configuracoes(BaseSettings):
    model_config = SettingsConfigDict(env_file=PASTA_RAIZ / ".env", extra="ignore")

    database_url: str
    jwt_segredo: str
    jwt_algoritmo: str = "HS256"
    jwt_expira_minutos: int = 30
    cookie_sessao_nome: str = "estudaaqui_sessao"
    frontend_url: str = "http://localhost:3000"

    # Administrador criado pelo seed (python -m app.seed).
    admin_nome: str = "Administrador"
    admin_email: str | None = None
    admin_senha: str | None = None

    # E-mail (SMTP). Os padrões apontam para o Mailpit do docker-compose.
    smtp_host: str = "localhost"
    smtp_porta: int = 1025
    smtp_usuario: str = ""
    smtp_senha: str = ""
    smtp_starttls: bool = False
    smtp_ssl: bool = False
    email_remetente: str = "nao-responda@example.com"
    email_remetente_nome: str = "EstudaAqui"
    # true = não envia de verdade (usado pelos testes automatizados).
    email_suprimir_envio: bool = False

    @field_validator("database_url")
    @classmethod
    def _usar_driver_psycopg(cls, valor: str) -> str:
        """Aceita `postgresql://...` (formato comum em hospedagens) e usa o psycopg 3.

        Sem isto o SQLAlchemy procuraria o driver antigo (psycopg2), que não
        está instalado.
        """
        for prefixo in ("postgresql://", "postgres://"):
            if valor.startswith(prefixo):
                return "postgresql+psycopg://" + valor[len(prefixo) :]
        return valor


configuracoes = Configuracoes()
