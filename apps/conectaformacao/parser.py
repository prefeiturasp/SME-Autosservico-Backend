"""Parser dos dados vindos do banco do Conecta Formação."""

from typing import Any


def parse_inteiros(
    linhas: list[dict[str, Any]], campos: tuple[str, ...]
) -> dict[str, int]:
    """Lê contadores da linha única do resultado (``NULL`` = 0)."""
    linha = linhas[0] if linhas else {}
    return {campo: int(linha.get(campo) or 0) for campo in campos}


def parse_por_situacao(linhas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Interpreta linhas ``(situacao, periodo, periodo_anterior, historico)``.

    A situação pode vir nula (``proposta.situacao`` aceita ``NULL``).
    """
    return [
        {
            "situacao": (
                int(linha["situacao"])
                if linha["situacao"] is not None
                else None
            ),
            "periodo": int(linha["periodo"] or 0),
            "periodo_anterior": int(linha["periodo_anterior"] or 0),
            "historico": int(linha["historico"] or 0),
        }
        for linha in linhas
    ]


def parse_dres(linhas: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Interpreta linhas ``(codigo, abreviacao, nome)``."""
    return [
        {
            "codigo": str(linha["codigo"]),
            "abreviacao": str(linha["abreviacao"] or ""),
            "nome": str(linha["nome"] or ""),
        }
        for linha in linhas
    ]
