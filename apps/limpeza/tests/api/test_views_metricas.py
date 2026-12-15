"""Testes da view de métricas do Limpeza."""

from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

from apps.limpeza.tests.conftest import PRESTADOR
from apps.limpeza.tests.services.test_service import DEGRADADO

pytestmark = pytest.mark.django_db

_CHAVE = "chave-correta"


@pytest.fixture(autouse=True)
def _api_key(settings) -> None:
    settings.API_KEY = _CHAVE
    cache.clear()


def _get(api_client: APIClient, **headers):
    return api_client.get(reverse("limpeza:metricas"), **headers)


class TestMetricasLimpezaView:
    def test_exige_api_key(self, api_client: APIClient) -> None:
        response = _get(api_client)

        assert response.status_code == http_status.HTTP_401_UNAUTHORIZED

    def test_retorna_contrato_completo(
        self, api_client: APIClient, banco: list[str]
    ) -> None:
        response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        corpo = response.json()
        assert corpo["fechamentos"]["fiscal_nao_atendido"] == 1
        assert corpo["ocorrencias_por_prestador"] == [
            {"prestador": PRESTADOR, "ocorrencias": 4}
        ]
        assert corpo["valores_pagos_no_mes"] == {
            "ano": 2026,
            "mes": 10,
            "por_prestador": [
                {"prestador": PRESTADOR, "valor": "4350.50"},
                {"prestador": "Prestador 2", "valor": "3350.00"},
            ],
        }
        assert corpo["contratos"] == [
            {
                "termo": "TC 01/2023",
                "prestador": PRESTADOR,
                "vigencia": "2024-12-31",
            }
        ]

    def test_contrato_degradado_preserva_nulos(
        self, api_client: APIClient
    ) -> None:
        with patch(
            "apps.limpeza.service.obter_metricas", return_value=DEGRADADO
        ):
            response = _get(api_client, HTTP_X_API_KEY=_CHAVE)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == DEGRADADO
