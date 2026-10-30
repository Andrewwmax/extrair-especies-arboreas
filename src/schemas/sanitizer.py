import re
import unicodedata
from typing import Annotated
from pydantic import BeforeValidator, Field

# Expressão regular cobrindo separadores especiais:
# Espaços (inclusive NBSP, tabs, quebras de linha),
# Hífens e travessões (-, –, —), underscores (_),
# Apóstrofos e aspas (', ’, ‘, ", “, ”, `, ´),
# Pontuações e delimitadores (., ,, :, ;, (, ), [, ], {, }, <, >, /, \, |),
# Símbolos conectivos comuns (&, +, *, @, #, %, ~, ^)
SEPARATORS_PATTERN = re.compile(
    r"[\s\-_–—.,:;/\\|()\[\]{}<>\x27\"\u2018\u2019\u201c\u201d\`´+*&#@%~^]+"
)

def sanitize_nomenclature(value: str) -> str:
    """
    Sanitiza uma string de nomenclatura botânica para aceitar exclusivamente
    letras minúsculas e underscore (_) como separador de palavras.

    Passos:
    1. Converte para string e strip de espaços.
    2. Decompõe caracteres Unicode acentuados (NFKD) e remove marcas diacríticas
       combinantes (unicodedata.combining), convertendo acentos para a letra base
       correspondente (ex: 'ç' -> 'c', 'é' -> 'e', 'ã' -> 'a').
    3. Converte apóstrofos (ASCII ' e tipográficos ’/‘), hífens, travessões, aspas,
       pontuações, barras e símbolos separadores em underscore (_).
    4. Converte todo o texto para lowercase [a-z].
    5. Remove qualquer caractere que não seja letra minúscula [a-z] ou underscore [_]
       (ex: números 0-9 e caracteres não-latinos residuais).
    6. Colapsa múltiplos underscores consecutivos em um único underscore.
    7. Remove underscores das extremidades (leading e trailing).
    """
    if not isinstance(value, str):
        value = str(value)

    # 1. Decomposição Unicode NFKD preservando caracteres não combinantes
    nfkd = unicodedata.normalize("NFKD", value)
    without_accents = "".join(c for c in nfkd if not unicodedata.combining(c))

    # 2. Converte apóstrofos, hífens, travessões e separadores especiais em underscore (_)
    substituted = SEPARATORS_PATTERN.sub("_", without_accents)

    # 3. Converte para lowercase
    lowered = substituted.lower()

    # 4. Remove estritamente números e qualquer coisa fora de [a-z_]
    letters_only = re.sub(r"[^a-z_]", "", lowered)

    # 5. Reduz múltiplos underscores para apenas um e remove das extremidades
    collapsed = re.sub(r"_+", "_", letters_only)
    return collapsed.strip("_")


def validate_letters_and_underscore(value: str) -> str:
    """
    Validador estrito que assegura que a string contém apenas letras minúsculas e underscores.
    """
    sanitized = sanitize_nomenclature(value)
    if not sanitized:
        raise ValueError("A nomenclatura fornecida não contém nenhuma letra válida após a sanitização.")
    return sanitized


# Tipo customizado Pydantic para uso em modelos de dados
SanitizedNomenclature = Annotated[
    str,
    BeforeValidator(validate_letters_and_underscore),
    Field(
        description="Nomenclatura sanitizada contendo exclusivamente letras minúsculas (a-z) e underscores (_).",
        examples=["carvalho_do_cerrado_roupala_montana", "ipe_roxo"]
    )
]
