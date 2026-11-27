"""Banco simulado do Limpeza: cada query devolve as linhas cadastradas."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import patch

import pytest

from apps.limpeza import queries

PRESTADOR = "Fundação Instituto de Administração"

# Fechamentos, ocorrências e contratos seguem o banco de homologação usado
# no discovery (AB#158716). Lá não há boletim de medição, então os valores
# pagos são ilustrativos.
RESPOSTAS: dict[str, list[dict[str, Any]]] = {
    queries.FECHAMENTOS: [
        {
            "total": 1,
            "automatico_atendido": 0,
            "automatico_nao_atendido": 0,
            "fiscal_atendido": 0,
            "fiscal_nao_atendido": 1,
        }
    ],
    queries.OCORRENCIAS_POR_PRESTADOR: [
        {"prestador": PRESTADOR, "ocorrencias": 4}
    ],
    queries.VALORES_PAGOS_NO_MES: [
        {
            "ano": 2026,
            "mes": 10,
            "prestador": PRESTADOR,
            "valor": Decimal("4350.5"),
        },
        {
            "ano": 2026,
            "mes": 10,
            "prestador": "Prestador 2",
            "valor": Decimal("3350"),
        },
    ],
    queries.CONTRATOS: [
        {
            "termo": "TC 01/2023",
            "prestador": PRESTADOR,
            "vigencia": date(2024, 12, 31),
        }
    ],
}


@pytest.fixture
def banco() -> Iterator[list[str]]:
    """Simula o banco do Limpeza; devolve as queries recebidas."""
    chamadas: list[str] = []

    def consultar(query: str, params: Any = ()) -> list[dict[str, Any]]:
        chamadas.append(query)
        return RESPOSTAS[query]

    with patch("apps.limpeza.client.consultar", side_effect=consultar):
        yield chamadas
