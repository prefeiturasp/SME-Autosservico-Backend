"""Testes da view de métricas do Conecta Formação."""

from datetime import date
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status as http_status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

_CHAVE = "chave-correta"


@pytest.fixture(autouse=True)
def _api_key(settings) -> None:
    settings.API_KEY = _CHAVE
    cache.clear()


def _get(api_client: APIClient, params: dict[str, str] | None = None):
    return api_client.get(
        reverse("conectaformacao:metricas"), params, HTTP_X_API_KEY=_CHAVE
    )


class TestMetricasConectaFormacaoView:
    def test_rota_do_contrato(self) -> None:
        assert (
            reverse("conectaformacao:metricas")
            == "/api/v1/conecta-formacao/metricas/"
        )

    def test_exige_api_key(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("conectaformacao:metricas"))

        assert response.status_code == http_status.HTTP_401_UNAUTHORIZED

    def test_retorna_contrato_completo(
        self, api_client: APIClient, banco
    ) -> None:
        response = _get(
            api_client,
            {
                "data_inicio": "2024-05-01",
                "data_fim": "2024-06-01",
                "dre": "108200",
            },
        )

        assert response.status_code == http_status.HTTP_200_OK
        corpo = response.json()
        assert corpo["filtros"] == {
            "data_inicio": "2024-05-01",
            "data_fim": "2024-06-01",
            "periodo_anterior_inicio": "2024-04-01",
            "dre": "108200",
        }
        assert corpo["usuarios"] == {
            "acessaram_30_dias": 0,
            "cadastrados": 21745,
        }
        assert corpo["propostas"]["periodo"] == 23
        assert corpo["propostas"]["por_situacao"][0] == {
            "situacao": 1,
            "descricao": "Publicada",
            "quantidade": 20,
        }
        assert corpo["inscricoes"]["periodo_anterior"] == 0
        assert len(corpo["inscricoes"]["por_situacao"]) == 6
        assert corpo["dres"][0]["codigo"] == "108100"

    def test_sem_filtros_usa_o_mes_corrente(
        self, api_client: APIClient
    ) -> None:
        with patch(
            "apps.conectaformacao.service.obter_metricas",
            return_value=_DEGRADADO,
        ) as obter:
            response = _get(api_client)

        assert response.status_code == http_status.HTTP_200_OK
        obter.assert_called_once_with(
            data_inicio=None, data_fim=None, dre=None
        )

    def test_filtros_viram_datas(self, api_client: APIClient) -> None:
        with patch(
            "apps.conectaformacao.service.obter_metricas",
            return_value=_DEGRADADO,
        ) as obter:
            _get(
                api_client,
                {"data_inicio": "2024-05-01", "data_fim": "2024-06-01"},
            )

        obter.assert_called_once_with(
            data_inicio=date(2024, 5, 1), data_fim=date(2024, 6, 1), dre=None
        )

    @pytest.mark.parametrize(
        "params",
        [
            {"data_inicio": "2026-01-01"},
            {"data_fim": "2026-01-01"},
            {"data_inicio": "2026-09-22", "data_fim": "2026-01-01"},
            # O fim é exclusivo: período vazio não é aceito.
            {"data_inicio": "2026-01-01", "data_fim": "2026-01-01"},
            {"data_inicio": "01/01/2026", "data_fim": "2026-02-01"},
            {"dre": "butanta"},
        ],
    )
    def test_filtros_invalidos(
        self, api_client: APIClient, params: dict[str, str]
    ) -> None:
        response = _get(api_client, params)

        assert response.status_code == http_status.HTTP_400_BAD_REQUEST

    def test_contrato_degradado_preserva_nulos(
        self, api_client: APIClient
    ) -> None:
        with patch(
            "apps.conectaformacao.service.obter_metricas",
            return_value=_DEGRADADO,
        ):
            response = _get(api_client)

        assert response.status_code == http_status.HTTP_200_OK
        assert response.json() == _DEGRADADO


_DEGRADADO = {
    "atualizado_em": None,
    "filtros": {
        "data_inicio": "2026-12-01",
        "data_fim": "2027-01-01",
        "periodo_anterior_inicio": "2026-11-01",
        "dre": None,
    },
    "dres": None,
    "usuarios": None,
    "propostas": None,
    "inscricoes": None,
}
