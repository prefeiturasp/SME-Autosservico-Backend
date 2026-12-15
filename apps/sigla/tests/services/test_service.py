"""Testes do cache e da degradação do serviço do SIGLA."""

from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from django.core.cache import cache

from apps.sigla import queries
from apps.sigla import service
from apps.sigla.tests.conftest import Banco

_BLOCOS = (
    "convocacao",
    "candidatos",
    "vagas",
    "escolhas",
    "gestao",
    "relatorios",
)


@pytest.fixture(autouse=True)
def _limpar_cache() -> None:
    cache.clear()


def _quebrar(banco: Banco, alvo: str) -> None:
    """Faz a consulta informada falhar no banco simulado."""
    original = banco.consultar

    def consultar(query: str, params: Any = ()) -> list[dict[str, Any]]:
        if query == alvo:
            raise psycopg.OperationalError("indisponivel")
        return original(query, params)

    banco.consultar = consultar  # type: ignore[method-assign]


class TestService:
    def test_sucesso_monta_contrato_e_cacheia(self, banco: Banco) -> None:
        contrato = service.obter_metricas()

        assert contrato["atualizado_em"] is not None
        assert all(contrato[bloco] is not None for bloco in _BLOCOS)
        assert contrato["vagas"]["preenchidas"] == 103
        consultas = len(banco.consultas)

        service.obter_metricas()
        assert len(banco.consultas) == consultas

    def test_falha_de_um_bloco_nao_derruba_os_demais(
        self, banco: Banco
    ) -> None:
        _quebrar(banco, queries.RELATORIOS_POR_TIPO)
        with patch("apps.sigla.client.consultar", banco.consultar):
            contrato = service.obter_metricas()

        assert contrato["relatorios"] is None
        assert contrato["atualizado_em"] is not None
        assert contrato["convocacao"] == {
            "criadas": 49,
            "em_andamento": 24,
            "finalizadas": 2,
        }

    def test_contrato_parcial_nao_e_cacheado(self, banco: Banco) -> None:
        _quebrar(banco, queries.VAGAS)
        with patch("apps.sigla.client.consultar", banco.consultar):
            parcial = service.obter_metricas()

        # Vagas alimenta dois blocos: os dois falham juntos.
        assert parcial["vagas"] is None
        assert parcial["escolhas"] is None
        assert service.obter_metricas()["vagas"] is not None

    def test_falha_total_degrada_para_nulos(self, banco: Banco) -> None:
        with patch(
            "apps.sigla.client.consultar",
            side_effect=psycopg.OperationalError("indisponivel"),
        ):
            contrato = service.obter_metricas()

        assert contrato == {
            "atualizado_em": None,
            **dict.fromkeys(_BLOCOS),
        }
