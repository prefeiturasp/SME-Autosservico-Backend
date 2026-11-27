"""Parser dos dados vindos do banco do Limpeza."""

from datetime import date
from decimal import Decimal
from typing import Any


def parse_inteiros(
    linhas: list[dict[str, Any]], campos: tuple[str, ...]
) -> dict[str, int]:
    """Lê contadores da linha única do resultado (``NULL`` = 0)."""
    linha = linhas[0] if linhas else {}
    return {campo: int(linha.get(campo) or 0) for campo in campos}


def parse_ocorrencias_por_prestador(
    linhas: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Interpreta linhas ``(prestador, ocorrencias)``."""
    return [
        {
            "prestador": str(linha["prestador"]),
            "ocorrencias": int(linha["ocorrencias"] or 0),
        }
        for linha in linhas
    ]


def parse_valores_por_prestador(
    linhas: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Interpreta linhas ``(ano, mes, prestador, valor)`` (``NULL`` = 0)."""
    return [
        {
            "ano": int(linha["ano"]),
            "mes": int(linha["mes"]),
            "prestador": str(linha["prestador"]),
            "valor": Decimal(linha["valor"] or 0),
        }
        for linha in linhas
    ]


def parse_contratos(linhas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Interpreta linhas ``(termo, prestador, vigencia)``."""
    contratos: list[dict[str, Any]] = []
    for linha in linhas:
        vigencia: date | None = linha.get("vigencia")
        contratos.append(
            {
                "termo": str(linha["termo"]),
                "prestador": str(linha["prestador"]),
                "vigencia": vigencia,
            }
        )
    return contratos
