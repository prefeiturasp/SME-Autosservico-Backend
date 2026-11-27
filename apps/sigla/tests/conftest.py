"""Fixtures dos testes do SIGLA."""

from collections.abc import Iterator
from decimal import Decimal
from typing import Any
from unittest.mock import patch

import pytest

from apps.sigla import queries

# Linhas de exemplo por consulta, com os números do ambiente de
# homologação usados no discovery.
RESPOSTAS: dict[str, list[dict[str, Any]]] = {
    queries.CONVOCACAO_STATUS: [
        {"criadas": 49, "em_andamento": 24, "finalizadas": 2}
    ],
    queries.CANDIDATOS: [
        {"habilitados": 13177, "convocados": 786, "lista_especifica": 2339}
    ],
    # ``sum`` de inteiro chega como ``Decimal`` pelo psycopg.
    queries.AUTORIZACOES_PUBLICADAS: [{"total": Decimal(998)}],
    queries.ESCOLHAS_POR_SITUACAO: [
        {
            "escolha": 125,
            "nao_escolha": 39,
            "reconvocacao": 53,
            "escolha_com_vaga": 125,
        }
    ],
    queries.ESCOLHAS_ACAO_JUDICIAL: [{"total": 0}],
    queries.VAGAS: [
        {
            "importadas": Decimal(4924),
            "restantes": Decimal(4821),
            "disponiveis": Decimal(4926),
        }
    ],
    queries.CONVOCACOES_POR_CONCURSO: [
        {"label": "Concurso de Exemplo 3", "total": 126},
        {"label": None, "total": 2},
        {"label": "ACESSO DIRETOR DE ESCOLA N04 210322", "total": 14},
    ],
    queries.CONVOCACOES_POR_CARGO: [
        {"label": "PROFESSOR DE EDUCACAO INFANTIL", "total": 786}
    ],
    queries.CONVOCACOES_POR_ANO: [
        {"ano": 2026, "total": 700},
        {"ano": 2025, "total": 86},
    ],
    queries.ESCOLHAS_POR_DRE: [
        {"label": "DIRETORIA REGIONAL DE EDUCACAO BUTANTA", "total": 70},
        {"label": "DIRETORIA REGIONAL DE EDUCACAO SAO MIGUEL", "total": 3},
        {"label": "DRE JACANA / TREMEMBE", "total": 5},
    ],
    queries.RELATORIOS_POR_TIPO: [
        {"label": "LAUDA_VAGAS", "total": 72},
        {"label": "SUMULA_NAO_ESCOLHAS", "total": 7},
        {"label": "TIPO_NOVO", "total": 1},
    ],
}


class Banco:
    """Banco do SIGLA simulado, respondendo por query."""

    def __init__(self) -> None:
        """Começa com as linhas de exemplo e sem consultas."""
        self.respostas = dict(RESPOSTAS)
        self.consultas: list[str] = []

    def consultar(self, query: str, params: Any = ()) -> list[dict[str, Any]]:
        """Devolve as linhas cadastradas para a query."""
        self.consultas.append(query)
        return self.respostas[query]


@pytest.fixture
def banco() -> Iterator[Banco]:
    """Troca o cliente do SIGLA pelo banco simulado."""
    simulado = Banco()
    with patch("apps.sigla.client.consultar", simulado.consultar):
        yield simulado
