"""Serviço de métricas do SGP."""

import logging
import time
from collections.abc import Callable
from typing import Any

import psycopg
from django.core.cache import cache
from django.utils import timezone

from apps.sgp import handler
from apps.sgp.periodo import Periodo

logger = logging.getLogger(__name__)

CACHE_TTL_SEGUNDOS = 3600
CACHE_TTL_PERIODOS_SEGUNDOS = 6 * 3600
CHAVE_CACHE_PERIODOS = "sgp:periodos"


def _chave_cache(periodo: Periodo) -> str:
    """Chave de cache do contrato, por ano, segmento, semestre e bimestre."""
    return (
        f"sgp:metricas:{periodo.ano_letivo}:{periodo.segmento}:"
        f"{periodo.semestre or 0}:{periodo.bimestre}"
    )


def _contrato(
    periodo: Periodo,
    *,
    atualizado_em: str | None,
    usuarios: dict[str, Any] | None,
    frequencias: dict[str, Any] | None,
    sondagens: dict[str, Any] | None,
    fechamento: dict[str, Any] | None,
    conselho_classe: dict[str, Any] | None,
) -> dict[str, Any]:
    """Monta o contrato de métricas do SGP."""
    return {
        "atualizado_em": atualizado_em,
        "ano_letivo": periodo.ano_letivo,
        "bimestre": periodo.bimestre,
        "periodo": periodo.como_contrato(),
        "usuarios": usuarios,
        "frequencias": frequencias,
        "sondagens": sondagens,
        "fechamento": fechamento,
        "conselho_classe": conselho_classe,
    }


def _indisponivel(periodo: Periodo) -> dict[str, Any]:
    """Contrato degradado: todos os blocos nulos."""
    return _contrato(
        periodo,
        atualizado_em=None,
        usuarios=None,
        frequencias=None,
        sondagens=None,
        fechamento=None,
        conselho_classe=None,
    )


def _coletar(
    nome: str, coletor: Callable[[], dict[str, Any]]
) -> dict[str, Any] | None:
    """Coleta um bloco do contrato; em falha de banco, devolve ``None``.

    Cada bloco falha sozinho: uma consulta lenta ou quebrada não derruba os
    demais. O tempo de cada bloco vai para o log, para achar a consulta
    lenta sem depender do traceback de worker morto.
    """
    inicio = time.perf_counter()
    try:
        bloco = coletor()
    except psycopg.Error:
        logger.exception("Falha ao coletar o bloco %s do SGP", nome)
        return None
    logger.info(
        "Bloco %s do SGP coletado em %.2fs",
        nome,
        time.perf_counter() - inicio,
    )
    return bloco


def obter_metricas(periodo: Periodo) -> dict[str, Any]:
    """Retorna o contrato de métricas do SGP para o período.

    Só fechamento e conselho filtram por segmento e semestre. Bloco que
    falhar vem nulo; o contrato só é cacheado com todos os blocos, para a
    próxima chamada tentar de novo o que faltou.
    """
    chave = _chave_cache(periodo)
    cacheado: dict[str, Any] | None = cache.get(chave)
    if cacheado is not None:
        return cacheado

    ano_letivo, bimestre = periodo.ano_letivo, periodo.bimestre
    blocos = {
        "usuarios": _coletar("usuarios", handler.obter_usuarios),
        "frequencias": _coletar(
            "frequencias",
            lambda: handler.obter_frequencias(ano_letivo, bimestre),
        ),
        "sondagens": _coletar(
            "sondagens",
            lambda: handler.obter_sondagens(ano_letivo, bimestre),
        ),
        "fechamento": _coletar(
            "fechamento", lambda: handler.obter_fechamento(periodo)
        ),
        "conselho_classe": _coletar(
            "conselho_classe",
            lambda: handler.obter_conselho_classe(periodo),
        ),
    }
    if all(bloco is None for bloco in blocos.values()):
        return _indisponivel(periodo)

    contrato = _contrato(
        periodo, atualizado_em=timezone.now().isoformat(), **blocos
    )
    if all(bloco is not None for bloco in blocos.values()):
        cache.set(chave, contrato, CACHE_TTL_SEGUNDOS)
    return contrato


def obter_periodos() -> dict[str, Any]:
    """Opções do filtro de período do ano letivo corrente.

    Se o banco falhar, devolve ``periodos`` nulo e não cacheia.
    """
    cacheado: dict[str, Any] | None = cache.get(CHAVE_CACHE_PERIODOS)
    if cacheado is not None:
        return cacheado

    ano_corrente = timezone.localdate().year
    try:
        contrato = {
            "periodos": handler.obter_periodos(ano_corrente, ano_corrente)
        }
    except psycopg.Error:
        logger.exception("Falha ao coletar períodos do SGP")
        return {"periodos": None}

    cache.set(CHAVE_CACHE_PERIODOS, contrato, CACHE_TTL_PERIODOS_SEGUNDOS)
    return contrato
