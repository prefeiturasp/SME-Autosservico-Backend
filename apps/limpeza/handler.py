"""Handlers dos dados do Limpeza.

Cada função consulta o banco (``client``), interpreta as linhas
(``parser``) e monta o bloco do contrato (``mapper``).
"""

from typing import Any

from apps.limpeza import client
from apps.limpeza import mapper
from apps.limpeza import parser
from apps.limpeza import queries

_CAMPOS_FECHAMENTOS = (
    "total",
    "automatico_atendido",
    "automatico_nao_atendido",
    "fiscal_atendido",
    "fiscal_nao_atendido",
)


def obter_fechamentos() -> dict[str, int]:
    """Coleta e monta o bloco ``fechamentos`` do contrato."""
    return mapper.mapear_fechamentos(
        parser.parse_inteiros(
            client.consultar(queries.FECHAMENTOS), _CAMPOS_FECHAMENTOS
        )
    )


def obter_ocorrencias_por_prestador() -> list[dict[str, Any]]:
    """Coleta e monta a lista ``ocorrencias_por_prestador`` do contrato."""
    return mapper.mapear_ocorrencias_por_prestador(
        parser.parse_ocorrencias_por_prestador(
            client.consultar(queries.OCORRENCIAS_POR_PRESTADOR)
        )
    )


def obter_valores_pagos_no_mes() -> dict[str, Any]:
    """Coleta e monta o bloco ``valores_pagos_no_mes`` do contrato."""
    return mapper.mapear_valores_pagos(
        parser.parse_valores_por_prestador(
            client.consultar(queries.VALORES_PAGOS_NO_MES)
        )
    )


def obter_contratos() -> list[dict[str, Any]]:
    """Coleta e monta a lista ``contratos`` do contrato."""
    return mapper.mapear_contratos(
        parser.parse_contratos(client.consultar(queries.CONTRATOS))
    )
