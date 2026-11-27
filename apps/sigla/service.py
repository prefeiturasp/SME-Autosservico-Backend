"""Serviço de métricas do SIGLA."""

import logging
import time
from collections.abc import Callable
from typing import Any

import psycopg
from django.core.cache import cache
from django.utils import timezone

from apps.sigla import handler

logger = logging.getLogger(__name__)

CACHE_TTL_SEGUNDOS = 3600

CHAVE_CACHE = "sigla:metricas"


def _coletar(nome: str, coletor: Callable[[], Any]) -> Any | None:
    """Coleta um bloco do contrato; em falha de banco, devolve ``None``.

    Cada bloco falha sozinho: uma consulta lenta ou quebrada não derruba os
    demais. O tempo de cada bloco vai para o log.
    """
    inicio = time.perf_counter()
    try:
        bloco = coletor()
    except psycopg.Error:
        logger.exception("Falha ao coletar o bloco %s do SIGLA", nome)
        return None
    logger.info(
        "Bloco %s do SIGLA coletado em %.2fs",
        nome,
        time.perf_counter() - inicio,
    )
    return bloco


def obter_metricas() -> dict[str, Any]:
    """Retorna o contrato de métricas do SIGLA.

    O painel não tem seletor de período: tudo é a fotografia do momento.
    Bloco que falhar vem nulo; o contrato só é cacheado com todos os
    blocos, para a próxima chamada tentar de novo o que faltou.
    """
    cacheado: dict[str, Any] | None = cache.get(CHAVE_CACHE)
    if cacheado is not None:
        return cacheado

    blocos = {
        "convocacao": _coletar("convocacao", handler.obter_convocacao),
        "candidatos": _coletar("candidatos", handler.obter_candidatos),
        "vagas": _coletar("vagas", handler.obter_vagas),
        "escolhas": _coletar("escolhas", handler.obter_escolhas),
        "gestao": _coletar("gestao", handler.obter_gestao),
        "relatorios": _coletar("relatorios", handler.obter_relatorios),
    }
    falhou_tudo = all(bloco is None for bloco in blocos.values())
    contrato = {
        "atualizado_em": None if falhou_tudo else timezone.now().isoformat(),
        **blocos,
    }
    if all(bloco is not None for bloco in blocos.values()):
        cache.set(CHAVE_CACHE, contrato, CACHE_TTL_SEGUNDOS)
    return contrato
