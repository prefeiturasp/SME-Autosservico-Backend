"""Testes do mapper do Limpeza para o contrato."""

from datetime import date
from decimal import Decimal

from apps.limpeza import mapper


class TestMapear:
    def test_mapear_fechamentos(self) -> None:
        totais = {
            "total": 620,
            "automatico_atendido": 410,
            "automatico_nao_atendido": 55,
            "fiscal_atendido": 130,
            "fiscal_nao_atendido": 25,
        }

        assert mapper.mapear_fechamentos(totais) == totais

    def test_mapear_ocorrencias_ordena_por_quantidade_e_nome(self) -> None:
        assert mapper.mapear_ocorrencias_por_prestador(
            [
                {"prestador": "Zeta", "ocorrencias": 32},
                {"prestador": "Alfa", "ocorrencias": 32},
                {"prestador": "Beta", "ocorrencias": 42},
            ]
        ) == [
            {"prestador": "Beta", "ocorrencias": 42},
            {"prestador": "Alfa", "ocorrencias": 32},
            {"prestador": "Zeta", "ocorrencias": 32},
        ]

    def test_mapear_valores_pagos_usa_o_mes_das_linhas(self) -> None:
        valores = mapper.mapear_valores_pagos(
            [
                {
                    "ano": 2026,
                    "mes": 10,
                    "prestador": "Prestador 2",
                    "valor": Decimal("3350"),
                },
                {
                    "ano": 2026,
                    "mes": 10,
                    "prestador": "Prestador 1",
                    "valor": Decimal("4350.505"),
                },
            ]
        )

        assert valores == {
            "ano": 2026,
            "mes": 10,
            "por_prestador": [
                {"prestador": "Prestador 1", "valor": "4350.50"},
                {"prestador": "Prestador 2", "valor": "3350.00"},
            ],
        }

    def test_mapear_valores_pagos_sem_boletim_nao_tem_mes(self) -> None:
        assert mapper.mapear_valores_pagos([]) == {
            "ano": None,
            "mes": None,
            "por_prestador": [],
        }

    def test_mapear_contratos_formata_a_vigencia(self) -> None:
        assert mapper.mapear_contratos(
            [
                {
                    "termo": "TC 01/2023",
                    "prestador": "Prestador 1",
                    "vigencia": date(2024, 12, 31),
                },
                {"termo": "77", "prestador": "Prestador 2", "vigencia": None},
            ]
        ) == [
            {
                "termo": "TC 01/2023",
                "prestador": "Prestador 1",
                "vigencia": "2024-12-31",
            },
            {"termo": "77", "prestador": "Prestador 2", "vigencia": None},
        ]
