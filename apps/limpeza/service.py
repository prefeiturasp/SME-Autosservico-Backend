"""Serviço de métricas do Limpeza."""

import logging
import time
from typing import Any

import psycopg
from django.core.cache import cache
from django.utils import timezone

from apps.limpeza import handler

logger = logging.getLogger(__name__)

CHAVE_CACHE = "limpeza:metricas"
CACHE_TTL_SEGUNDOS = 3600


def _contrato(
    *,
    atualizado_em: str | None,
    fechamentos: dict[str, Any] | None,
    ocorrencias_por_prestador: list[dict[str, Any]] | None,
    valores_pagos_no_mes: dict[str, Any] | None,
    contratos: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    """Monta o contrato de métricas do Limpeza."""
    return {
        "atualizado_em": atualizado_em,
        "fechamentos": fechamentos,
        "ocorrencias_por_prestador": ocorrencias_por_prestador,
        "valores_pagos_no_mes": valores_pagos_no_mes,
        "contratos": contratos,
    }


def obter_metricas() -> dict[str, Any]:
    """Retorna o contrato de métricas do Limpeza.

    Se o banco falhar, devolve os blocos nulos e não grava o cache.
    """
    cacheado: dict[str, Any] | None = cache.get(CHAVE_CACHE)
    if cacheado is not None:
        return cacheado

    inicio_coleta = time.monotonic()
    try:
        contrato = _contrato(
            atualizado_em=timezone.now().isoformat(),
            fechamentos=handler.obter_fechamentos(),
            ocorrencias_por_prestador=(
                handler.obter_ocorrencias_por_prestador()
            ),
            valores_pagos_no_mes=handler.obter_valores_pagos_no_mes(),
            contratos=handler.obter_contratos(),
        )
    except psycopg.Error:
        logger.exception("Falha ao coletar métricas do Limpeza")
        return _contrato(
            atualizado_em=None,
            fechamentos=None,
            ocorrencias_por_prestador=None,
            valores_pagos_no_mes=None,
            contratos=None,
        )

    logger.info(
        "Métricas do Limpeza coletadas em %.0f ms",
        (time.monotonic() - inicio_coleta) * 1000,
    )
    cache.set(CHAVE_CACHE, contrato, CACHE_TTL_SEGUNDOS)
    return contrato
