"""Testes do parser dos dados do Conecta Formação."""

from decimal import Decimal

from apps.conectaformacao import parser


class TestParser:
    def test_parse_inteiros_nulo_e_vazio_viram_zero(self) -> None:
        assert parser.parse_inteiros([], ("a",)) == {"a": 0}
        assert parser.parse_inteiros([{"a": None}], ("a",)) == {"a": 0}
        assert parser.parse_inteiros([{"a": 7}], ("a",)) == {"a": 7}

    def test_parse_por_situacao(self) -> None:
        situacoes = parser.parse_por_situacao(
            [
                {
                    "situacao": Decimal(1),
                    "periodo": Decimal(20),
                    "periodo_anterior": None,
                    "historico": 26,
                }
            ]
        )

        assert situacoes == [
            {
                "situacao": 1,
                "periodo": 20,
                "periodo_anterior": 0,
                "historico": 26,
            }
        ]
        assert type(situacoes[0]["situacao"]) is int

    def test_parse_por_situacao_preserva_situacao_nula(self) -> None:
        # ``proposta.situacao`` aceita NULL no banco.
        situacoes = parser.parse_por_situacao(
            [
                {
                    "situacao": None,
                    "periodo": 1,
                    "periodo_anterior": 0,
                    "historico": 1,
                }
            ]
        )

        assert situacoes[0]["situacao"] is None

    def test_parse_dres(self) -> None:
        assert parser.parse_dres(
            [{"codigo": "108100", "abreviacao": "DRE - BT", "nome": None}]
        ) == [{"codigo": "108100", "abreviacao": "DRE - BT", "nome": ""}]
