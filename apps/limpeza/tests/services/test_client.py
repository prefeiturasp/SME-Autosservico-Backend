"""Testes do cliente de leitura do banco do Limpeza."""

from unittest.mock import patch

from apps.limpeza import client


class TestClient:
    def test_usa_a_dsn_do_limpeza(self, settings) -> None:
        settings.LIMPEZA_DSN = "dsn-limpeza"

        with patch(
            "apps.limpeza.client.executar_consulta_leitura",
            return_value=[{"total": 1}],
        ) as executar:
            linhas = client.consultar("select 1", {"x": 1})

        assert linhas == [{"total": 1}]
        executar.assert_called_once_with("dsn-limpeza", "select 1", {"x": 1})
