"""Testes do cliente de leitura do SIGLA."""

from unittest.mock import patch

from apps.sigla import client


class TestClient:
    def test_usa_dsn_do_sigla(self, settings) -> None:
        settings.SIGLA_DSN = "dsn-sigla"

        with patch(
            "apps.sigla.client.executar_consulta_leitura",
            return_value=[{"total": 1}],
        ) as executar:
            linhas = client.consultar("select 1")

        assert linhas == [{"total": 1}]
        executar.assert_called_once_with("dsn-sigla", "select 1", ())
