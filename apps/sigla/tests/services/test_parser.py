"""Testes do parser do SIGLA."""

from decimal import Decimal
from typing import Any

from apps.sigla import parser


class TestParseInteiros:
    def test_nulo_e_ausente_viram_zero(self) -> None:
        linhas = [{"a": None, "b": Decimal(3)}]

        assert parser.parse_inteiros(linhas, ("a", "b", "c")) == {
            "a": 0,
            "b": 3,
            "c": 0,
        }

    def test_sem_linhas_tudo_zero(self) -> None:
        assert parser.parse_inteiros([], ("total",)) == {"total": 0}


class TestParseContagem:
    def test_soma_rotulos_iguais_apos_tirar_espacos(self) -> None:
        linhas: list[dict[str, Any]] = [
            {"label": "Cargo A", "total": 2},
            {"label": " Cargo A ", "total": 3},
            {"label": None, "total": None},
        ]

        assert parser.parse_contagem(linhas) == {"Cargo A": 5, "": 0}


class TestParsePorAno:
    def test_mantem_a_ordem(self) -> None:
        linhas: list[dict[str, Any]] = [
            {"ano": 2026, "total": 1},
            {"ano": 2025, "total": None},
        ]

        assert parser.parse_por_ano(linhas) == [(2026, 1), (2025, 0)]
