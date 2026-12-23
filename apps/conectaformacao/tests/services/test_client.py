"""Testes do cliente de leitura do banco do Conecta Formação."""

from unittest.mock import patch

from apps.conectaformacao import client


class TestClient:
    def test_usa_a_dsn_do_conecta_formacao(self, settings) -> None:
        settings.CONECTA_FORMACAO_DSN = "dsn-conecta"

        with patch(
            "apps.conectaformacao.client.executar_consulta_leitura",
            return_value=[{"total": 1}],
        ) as executar:
            linhas = client.consultar("select 1", {"x": 1})

        assert linhas == [{"total": 1}]
        executar.assert_called_once_with("dsn-conecta", "select 1", {"x": 1})
