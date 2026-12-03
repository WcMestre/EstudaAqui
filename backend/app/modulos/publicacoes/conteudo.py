import nh3
from pydantic import HttpUrl, TypeAdapter, ValidationError

_URL_HTTP = TypeAdapter(HttpUrl)


def validar_url_externa(url: str) -> str:
    """Retorna uma URL HTTP(S) absoluta e sem credenciais embutidas."""
    # O parser WHATWG aceita certas URLs sem as barras. Exigir o esquema
    # explícito mantém o contrato do formulário e o do sanitizador iguais.
    if not url.lower().startswith(("https://", "http://")):
        raise ValueError("Informe um endereço HTTP ou HTTPS completo.")
    try:
        validada = _URL_HTTP.validate_python(url)
    except ValidationError:
        raise ValueError("Informe um endereço HTTP ou HTTPS válido.") from None
    if validada.username is not None or validada.password is not None:
        raise ValueError("O endereço não pode conter credenciais.")
    return str(validada)


def _filtrar_link(_tag: str, atributo: str, valor: str) -> str | None:
    if atributo != "href":
        return None
    try:
        return validar_url_externa(valor)
    except ValueError:
        return None


# O editor e o visualizador aceitam somente estes formatos. Limpar no servidor
# é obrigatório porque as issues futuras também podem enviar conteúdo via API.
_SANITIZADOR = nh3.Cleaner(
    tags={"p", "br", "strong", "b", "em", "i", "s", "ul", "ol", "li", "h2", "h3", "a"},
    clean_content_tags={"script", "style", "iframe", "svg", "math"},
    attributes={"a": {"href"}},
    attribute_filter=_filtrar_link,
    url_schemes={"http", "https"},
)
_TEXTO = nh3.Cleaner(tags=set(), clean_content_tags={"script", "style", "iframe", "svg", "math"})


def sanitizar_conteudo(html: str) -> str:
    limpo = _SANITIZADOR.clean(html)
    if not _TEXTO.clean(limpo).replace("&nbsp;", " ").strip():
        raise ValueError("Escreva o conteúdo do aviso.")
    return limpo
