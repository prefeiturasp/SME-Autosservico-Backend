"""Testes da view de métricas do SIGLA."""

from unittest.mock import patch

import pytest
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def _url() -> str:
    """Monta a URL da view de métricas do SIGLA."""
    return reverse("sigla:metricas")


_CONTRATO = {
    "atualizado_em": "2026-11-27T10:00:00-03:00",
    "convocacao": {"criadas": 49, "em_andamento": 24, "finalizadas": 2},
    "candidatos": {
        "habilitados": 13177,
        "convocados": 786,
        "reconvocados": 53,
        "realizaram_escolha": 125,
        "nao_realizaram_escolha": 39,
        "pendentes_escolha": 569,
        "autorizacoes_publicadas": 998,
        "lista_especifica": 2339,
    },
    "vagas": {
        "importadas": 4924,
        "disponiveis": 4926,
        "preenchidas": 103,
        "remanescentes": 4821,
    },
    "escolhas": {
        "realizadas": 125,
        "nao_realizadas": 39,
        "alteradas_acao_judicial": 0,
        "percentual_vagas_preenchidas": 2.5,
    },
    "gestao": {
        "convocacoes_por_concurso": [
            {"label": "Concurso de Exemplo 3", "value": 126}
        ],
        "convocacoes_por_cargo": [
            {"label": "PROFESSOR DE EDUCACAO INFANTIL", "value": 786}
        ],
        "convocacoes_por_ano": [{"label": "2026", "value": 786}],
        "escolhas_por_dre": [{"label": "Butantã", "value": 70}],
    },
    "relatorios": {
        "gerados_por_tipo": [
            {"tipo": "LAUDA_VAGAS", "label": "Laudas de Vagas", "value": 72}
        ],
        "total_gerados": 310,
        "total_downloads": None,
        "por_formato": None,
    },
}

_INDISPONIVEL = {
    "atualizado_em": None,
    "convocacao": None,
    "candidatos": None,
    "vagas": None,
    "escolhas": None,
    "gestao": None,
    "relatorios": None,
}


class TestMetricasSiglaView:
    def test_exige_api_key(self, api_client: APIClient) -> None:
        response = api_client.get(_url())

        assert response.status_code == http_status.HTTP_401_UNAUTHORIZED

    def test_entrega_o_contrato(self, api_client: APIClient, settings) -> None:
        settings.API_KEY = "chave-correta"

        with patch(
            "apps.sigla.service.obter_metricas", return_value=_CONTRATO
        ):
            response = api_client.get(_url(), HTTP_X_API_KEY="chave-correta")

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == _CONTRATO

    def test_contrato_degradado_preserva_nulos(
        self, api_client: APIClient, settings
    ) -> None:
        settings.API_KEY = "chave-correta"

        with patch(
            "apps.sigla.service.obter_metricas", return_value=_INDISPONIVEL
        ):
            response = api_client.get(_url(), HTTP_X_API_KEY="chave-correta")

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == _INDISPONIVEL
