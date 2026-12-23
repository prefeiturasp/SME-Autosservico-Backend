"""Testes do período, do cache e da degradação do serviço."""

from collections.abc import Iterator
from datetime import date
from unittest.mock import patch

import psycopg
import pytest
from django.core.cache import cache

from apps.conectaformacao import queries
from apps.conectaformacao import service

_HOJE = date(2026, 12, 22)


@pytest.fixture(autouse=True)
def _ambiente() -> Iterator[None]:
    cache.clear()
    with patch(
        "apps.conectaformacao.service.timezone.localdate", return_value=_HOJE
    ):
        yield


class TestPeriodo:
    def test_sem_datas_vale_o_mes_corrente(self) -> None:
        assert service.resolver_janela(None, None, _HOJE) == (
            date(2026, 12, 1),
            date(2027, 1, 1),
        )

    def test_datas_informadas_valem_como_vieram(self) -> None:
        inicio, fim = date(2026, 3, 10), date(2026, 3, 20)

        assert service.resolver_janela(inicio, fim, _HOJE) == (inicio, fim)

    @pytest.mark.parametrize(
        ("inicio", "fim", "anterior"),
        [
            # Mês cheio: o período anterior é o mês anterior, e não 30 dias.
            (date(2026, 11, 1), date(2026, 12, 1), date(2026, 10, 1)),
            (date(2026, 3, 1), date(2026, 4, 1), date(2026, 2, 1)),
            (date(2026, 1, 1), date(2026, 2, 1), date(2025, 12, 1)),
            # Trimestre e ano cheios.
            (date(2026, 4, 1), date(2026, 7, 1), date(2026, 1, 1)),
            (date(2026, 1, 1), date(2027, 1, 1), date(2025, 1, 1)),
            # Intervalo livre: mesma duração, em dias.
            (date(2026, 3, 10), date(2026, 3, 20), date(2026, 2, 28)),
        ],
    )
    def test_inicio_do_periodo_anterior(
        self, inicio: date, fim: date, anterior: date
    ) -> None:
        assert service.inicio_do_periodo_anterior(inicio, fim) == anterior


class TestService:
    def test_sucesso_monta_contrato_e_cacheia(self, banco) -> None:
        contrato = service.obter_metricas()

        assert contrato["atualizado_em"] is not None
        assert contrato["filtros"] == {
            "data_inicio": "2026-12-01",
            "data_fim": "2027-01-01",
            "periodo_anterior_inicio": "2026-11-01",
            "dre": None,
        }
        assert contrato["dres"] == [
            {
                "codigo": "108100",
                "abreviacao": "DRE - BT",
                "nome": "Diretoria Regional de Educação Butantã",
            }
        ]
        assert contrato["usuarios"] == {
            "acessaram_30_dias": 0,
            "cadastrados": 21745,
        }
        assert contrato["propostas"]["periodo"] == 23
        assert contrato["propostas"]["historico"] == 26
        assert contrato["inscricoes"]["periodo"] == 2467
        assert contrato["inscricoes"]["historico"] == 2469

        total_chamadas = len(banco)
        assert service.obter_metricas() == contrato
        assert len(banco) == total_chamadas

    def test_filtros_viram_parametros_das_consultas(self, banco) -> None:
        service.obter_metricas(
            data_inicio=date(2024, 5, 1),
            data_fim=date(2024, 6, 1),
            dre="108200",
        )

        parametros = dict(banco)[queries.INSCRICOES_POR_SITUACAO]
        assert parametros == {
            "inicio": date(2024, 5, 1),
            "fim": date(2024, 6, 1),
            "anterior": date(2024, 4, 1),
            "dre": "108200",
        }
        assert dict(banco)[queries.PROPOSTAS_POR_SITUACAO] == parametros

    def test_cache_separa_as_combinacoes_de_filtro(self, banco) -> None:
        service.obter_metricas()
        total_chamadas = len(banco)

        service.obter_metricas(dre="108200")

        assert len(banco) == 2 * total_chamadas

    def test_falha_do_banco_degrada_para_nulos(self) -> None:
        with patch(
            "apps.conectaformacao.client.consultar",
            side_effect=psycopg.OperationalError("indisponivel"),
        ):
            contrato = service.obter_metricas(dre="108200")

        assert contrato == {
            "atualizado_em": None,
            "filtros": {
                "data_inicio": "2026-12-01",
                "data_fim": "2027-01-01",
                "periodo_anterior_inicio": "2026-11-01",
                "dre": "108200",
            },
            "dres": None,
            "usuarios": None,
            "propostas": None,
            "inscricoes": None,
        }

    def test_falha_nao_e_cacheada(self, banco) -> None:
        with patch(
            "apps.conectaformacao.client.consultar",
            side_effect=psycopg.OperationalError("timeout"),
        ):
            service.obter_metricas()

        assert service.obter_metricas()["atualizado_em"] is not None
