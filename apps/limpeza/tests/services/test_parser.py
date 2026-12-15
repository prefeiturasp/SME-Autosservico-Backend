"""Testes do parser dos dados do Limpeza."""

from datetime import date
from decimal import Decimal

from apps.limpeza import parser


class TestParser:
    def test_parse_inteiros_nulo_e_vazio_viram_zero(self) -> None:
        assert parser.parse_inteiros([], ("a",)) == {"a": 0}
        assert parser.parse_inteiros([{"a": None}], ("a",)) == {"a": 0}
        assert parser.parse_inteiros([{"a": 7}], ("a",)) == {"a": 7}

    def test_parse_ocorrencias_por_prestador(self) -> None:
        prestadores = parser.parse_ocorrencias_por_prestador(
            [{"prestador": "Prestador 1", "ocorrencias": Decimal(42)}]
        )

        assert prestadores == [{"prestador": "Prestador 1", "ocorrencias": 42}]
        assert type(prestadores[0]["ocorrencias"]) is int

    def test_parse_valores_por_prestador(self) -> None:
        valores = parser.parse_valores_por_prestador(
            [
                {
                    "ano": 2026,
                    "mes": 10,
                    "prestador": "Prestador 1",
                    "valor": Decimal("4350.5"),
                },
                {
                    "ano": 2026,
                    "mes": 10,
                    "prestador": "Prestador 2",
                    "valor": None,
                },
            ]
        )

        assert valores == [
            {
                "ano": 2026,
                "mes": 10,
                "prestador": "Prestador 1",
                "valor": Decimal("4350.5"),
            },
            {
                "ano": 2026,
                "mes": 10,
                "prestador": "Prestador 2",
                "valor": Decimal(0),
            },
        ]

    def test_parse_contratos_aceita_vigencia_nula(self) -> None:
        contratos = parser.parse_contratos(
            [
                {
                    "termo": "TC 01/2023",
                    "prestador": "Prestador 1",
                    "vigencia": date(2024, 12, 31),
                },
                {"termo": 77, "prestador": "Prestador 2", "vigencia": None},
            ]
        )

        assert contratos == [
            {
                "termo": "TC 01/2023",
                "prestador": "Prestador 1",
                "vigencia": date(2024, 12, 31),
            },
            {"termo": "77", "prestador": "Prestador 2", "vigencia": None},
        ]
