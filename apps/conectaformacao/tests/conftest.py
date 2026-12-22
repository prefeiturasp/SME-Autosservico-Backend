"""Banco simulado do Conecta Formação: cada query devolve suas linhas."""

from collections.abc import Iterator
from typing import Any
from unittest.mock import patch

import pytest

from apps.conectaformacao import queries

# Totais do banco de homologação usado no discovery (AB#159858), no
# período de 05/2024 e sem filtro de DRE.
RESPOSTAS: dict[str, list[dict[str, Any]]] = {
    queries.USUARIOS: [{"acessaram_30_dias": 0, "cadastrados": 21745}],
    queries.PROPOSTAS_POR_SITUACAO: [
        {"situacao": 1, "periodo": 20, "periodo_anterior": 0, "historico": 20},
        {"situacao": 2, "periodo": 2, "periodo_anterior": 0, "historico": 5},
        {"situacao": 11, "periodo": 1, "periodo_anterior": 0, "historico": 1},
    ],
    queries.INSCRICOES_POR_SITUACAO: [
        {
            "situacao": 3,
            "periodo": 2446,
            "periodo_anterior": 0,
            "historico": 2446,
        },
        {"situacao": 4, "periodo": 18, "periodo_anterior": 0, "historico": 19},
        {"situacao": 1, "periodo": 3, "periodo_anterior": 0, "historico": 4},
    ],
    queries.DRES: [
        {
            "codigo": "108100",
            "abreviacao": "DRE - BT",
            "nome": "Diretoria Regional de Educação Butantã",
        }
    ],
}


@pytest.fixture
def banco() -> Iterator[list[tuple[str, Any]]]:
    """Simula o banco; devolve as chamadas ``(query, params)`` recebidas."""
    chamadas: list[tuple[str, Any]] = []

    def consultar(query: str, params: Any = ()) -> list[dict[str, Any]]:
        chamadas.append((query, params))
        return RESPOSTAS[query]

    with patch("apps.conectaformacao.client.consultar", side_effect=consultar):
        yield chamadas
