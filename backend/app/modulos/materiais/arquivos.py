import re
from dataclasses import dataclass
from pathlib import Path
from stat import S_ISREG

from fastapi.responses import FileResponse

from app.erros import ErroAPI

_MIME_SIMPLES = re.compile(r"[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+")
_TIPOS_INLINE = {
    "application/pdf",
    "image/avif",
    "image/gif",
    "image/jpeg",
    "image/png",
    "image/webp",
    "video/mp4",
    "video/webm",
}


@dataclass(frozen=True)
class ArquivoAutorizado:
    """Metadados encontrados depois de aplicar o escopo do usuário no banco."""

    nome_original: str
    nome_armazenado: str
    mime: str


def arquivo_nao_encontrado() -> ErroAPI:
    return ErroAPI(404, "arquivo_nao_encontrado", "Arquivo não encontrado.")


def responder_arquivo(
    raiz_armazenamento: Path, arquivo: ArquivoAutorizado, *, baixar: bool
) -> FileResponse:
    """Entrega o arquivo já autorizado com o mesmo formato para professor e aluno."""
    # O storage da #17 deve ficar privado e usar um nome gerado na gravação.
    # Mesmo que um registro antigo esteja incorreto, só abrimos arquivos
    # diretamente dentro dessa raiz, inclusive após resolver links simbólicos.
    nome = arquivo.nome_armazenado
    if not nome or any(caractere in nome for caractere in ("/", "\\", ":", "\x00")):
        raise arquivo_nao_encontrado()
    raiz = raiz_armazenamento.resolve()
    try:
        caminho = (raiz / nome).resolve(strict=True)
        if caminho.parent != raiz:
            raise arquivo_nao_encontrado()
        informacoes = caminho.stat()
    except (OSError, RuntimeError, ValueError):
        raise arquivo_nao_encontrado() from None

    # O FileResponse do Starlette gera 206 e Content-Range para Range válido.
    # Tipos de conteúdo ativo ou desconhecido só saem como anexo. Acesso é
    # checado a cada pedido, inclusive nos pedidos parciais de um vídeo.
    if not S_ISREG(informacoes.st_mode):
        raise arquivo_nao_encontrado()
    mime = arquivo.mime.lower()
    if not _MIME_SIMPLES.fullmatch(mime):
        mime = "application/octet-stream"
    nome_original = arquivo.nome_original.replace("\\", "/").rsplit("/", 1)[-1]
    nome_original = "".join(caractere for caractere in nome_original if caractere.isprintable())
    return FileResponse(
        caminho,
        stat_result=informacoes,
        filename=nome_original or "arquivo",
        media_type=mime,
        content_disposition_type="attachment" if baixar or mime not in _TIPOS_INLINE else "inline",
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private, no-store"},
    )
