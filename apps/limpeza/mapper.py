"""Mapper dos dados do Limpeza para o contrato de entrega ao BFF."""

from decimal import Decimal
from typing import Any

_CENTAVOS = Decimal("0.01")


def mapear_fechamentos(totais: dict[str, int]) -> dict[str, int]:
    """Monta o bloco ``fechamentos`` (os quatro recortes somam o total)."""
    return {
        "total": totais["total"],
        "automatico_atendido": totais["automatico_atendido"],
        "automatico_nao_atendido": totais["automatico_nao_atendido"],
        "fiscal_atendido": totais["fiscal_atendido"],
        "fiscal_nao_atendido": totais["fiscal_nao_atendido"],
    }


def mapear_ocorrencias_por_prestador(
    prestadores: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Monta a lista ``ocorrencias_por_prestador``, em ordem decrescente."""
    return sorted(
        (
            {"prestador": p["prestador"], "ocorrencias": p["ocorrencias"]}
            for p in prestadores
        ),
        key=lambda p: (-p["ocorrencias"], p["prestador"]),
    )


def mapear_valores_pagos(valores: list[dict[str, Any]]) -> dict[str, Any]:
    """Monta o bloco ``valores_pagos_no_mes``.

    O mês de referência vem das próprias linhas; sem boletim de medição,
    não há mês e a lista fica vazia. O valor vai em texto, com duas casas.
    """
    referencia = valores[0] if valores else {}
    ordenados = sorted(valores, key=lambda v: (-v["valor"], v["prestador"]))
    return {
        "ano": referencia.get("ano"),
        "mes": referencia.get("mes"),
        "por_prestador": [
            {
                "prestador": v["prestador"],
                "valor": str(v["valor"].quantize(_CENTAVOS)),
            }
            for v in ordenados
        ],
    }


def mapear_contratos(contratos: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Monta a lista ``contratos``, com a vigência em ``AAAA-MM-DD``."""
    return [
        {
            "termo": c["termo"],
            "prestador": c["prestador"],
            "vigencia": c["vigencia"].isoformat() if c["vigencia"] else None,
        }
        for c in contratos
    ]
