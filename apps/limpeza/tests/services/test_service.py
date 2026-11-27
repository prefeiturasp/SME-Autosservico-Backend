"""Testes do cache e da degradação do serviço do Limpeza."""

from unittest.mock import patch

import psycopg
import pytest
from django.core.cache import cache

from apps.limpeza import service
from apps.limpeza.tests.conftest import PRESTADOR

DEGRADADO = {
    "atualizado_em": None,
    "fechamentos": None,
    "ocorrencias_por_prestador": None,
    "valores_pagos_no_mes": None,
    "contratos": None,
}


@pytest.fixture(autouse=True)
def _limpar_cache() -> None:
    cache.clear()


class TestService:
    def test_sucesso_monta_contrato_e_cacheia(self, banco: list[str]) -> None:
        contrato = service.obter_metricas()

        assert contrato["atualizado_em"] is not None
        assert contrato["fechamentos"] == {
            "total": 1,
            "automatico_atendido": 0,
            "automatico_nao_atendido": 0,
            "fiscal_atendido": 0,
            "fiscal_nao_atendido": 1,
        }
        assert contrato["ocorrencias_por_prestador"] == [
            {"prestador": PRESTADOR, "ocorrencias": 4}
        ]
        assert contrato["valores_pagos_no_mes"] == {
            "ano": 2026,
            "mes": 10,
            "por_prestador": [
                {"prestador": PRESTADOR, "valor": "4350.50"},
                {"prestador": "Prestador 2", "valor": "3350.00"},
            ],
        }
        assert contrato["contratos"] == [
            {
                "termo": "TC 01/2023",
                "prestador": PRESTADOR,
                "vigencia": "2024-12-31",
            }
        ]

        total_chamadas = len(banco)
        assert service.obter_metricas() == contrato
        assert len(banco) == total_chamadas

    def test_falha_do_banco_degrada_para_nulos(self) -> None:
        with patch(
            "apps.limpeza.client.consultar",
            side_effect=psycopg.OperationalError("indisponivel"),
        ):
            assert service.obter_metricas() == DEGRADADO

    def test_falha_nao_e_cacheada(self, banco: list[str]) -> None:
        with patch(
            "apps.limpeza.client.consultar",
            side_effect=psycopg.OperationalError("timeout"),
        ):
            service.obter_metricas()

        assert service.obter_metricas()["atualizado_em"] is not None
