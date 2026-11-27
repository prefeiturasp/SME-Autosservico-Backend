"""Parser dos dados vindos do banco do SIGLA."""

from typing import Any


def _primeira(linhas: list[dict[str, Any]]) -> dict[str, Any]:
    """Primeira linha do resultado, ou vazia."""
    return linhas[0] if linhas else {}


def parse_inteiros(
    linhas: list[dict[str, Any]], campos: tuple[str, ...]
) -> dict[str, int]:
    """Lê contadores da linha única do resultado (``NULL`` = 0)."""
    linha = _primeira(linhas)
    return {campo: int(linha.get(campo) or 0) for campo in campos}


def parse_contagem(linhas: list[dict[str, Any]]) -> dict[str, int]:
    """Interpreta linhas ``(label, total)``; rótulo nulo vira ``""``.

    Rótulos que só diferem por espaços nas pontas são somados.
    """
    contagem: dict[str, int] = {}
    for linha in linhas:
        label = str(linha.get("label") or "").strip()
        contagem[label] = contagem.get(label, 0) + int(linha["total"] or 0)
    return contagem


def parse_por_ano(linhas: list[dict[str, Any]]) -> list[tuple[int, int]]:
    """Interpreta a série ``(ano, total)``, na ordem da consulta."""
    return [(int(linha["ano"]), int(linha["total"] or 0)) for linha in linhas]
