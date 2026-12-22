"""Serviço de métricas do Conecta Formação."""

import logging
import time
from datetime import date
from typing import Any

import psycopg
from django.core.cache import cache
from django.utils import timezone

from apps.conectaformacao import handler

logger = logging.getLogger(__name__)

CACHE_TTL_SEGUNDOS = 3600


def _primeiro_dia(ano: int, mes: int) -> date:
    """Primeiro dia do mês, aceitando ``mes`` fora de 1..12."""
    meses = ano * 12 + mes - 1
    return date(meses // 12, meses % 12 + 1, 1)


def resolver_janela(
    data_inicio: date | None, data_fim: date | None, hoje: date
) -> tuple[date, date]:
    """Converte os filtros de data na janela ``[inicio, fim)``.

    Sem datas, vale o mês corrente.
    """
    if data_inicio is not None and data_fim is not None:
        return data_inicio, data_fim
    return (
        _primeiro_dia(hoje.year, hoje.month),
        _primeiro_dia(hoje.year, hoje.month + 1),
    )


def inicio_do_periodo_anterior(inicio: date, fim: date) -> date:
    """Início do período anterior, que termina onde o período começa.

    Período de meses cheios (do dia 1 ao dia 1) recua o mesmo número de
    meses: o anterior a novembro é outubro inteiro, e não 30 dias. Os
    demais recuam a mesma duração, em dias.
    """
    if inicio.day == 1 and fim.day == 1:
        meses = (fim.year - inicio.year) * 12 + fim.month - inicio.month
        return _primeiro_dia(inicio.year, inicio.month - meses)
    return inicio - (fim - inicio)


def _chave_cache(inicio: date, fim: date, dre: str | None) -> str:
    """Chave de cache do contrato, pela janela resolvida e pela DRE."""
    return f"conectaformacao:metricas:{inicio}:{fim}:{dre or ''}"


def _contrato(
    filtros: dict[str, str | None],
    *,
    atualizado_em: str | None,
    dres: list[dict[str, str]] | None,
    usuarios: dict[str, int] | None,
    propostas: dict[str, Any] | None,
    inscricoes: dict[str, Any] | None,
) -> dict[str, Any]:
    """Monta o contrato de métricas do Conecta Formação."""
    return {
        "atualizado_em": atualizado_em,
        "filtros": filtros,
        "dres": dres,
        "usuarios": usuarios,
        "propostas": propostas,
        "inscricoes": inscricoes,
    }


def obter_metricas(
    data_inicio: date | None = None,
    data_fim: date | None = None,
    dre: str | None = None,
) -> dict[str, Any]:
    """Retorna o contrato de métricas do Conecta Formação para os filtros.

    Se o banco falhar, devolve os blocos nulos e não grava o cache.
    """
    inicio, fim = resolver_janela(data_inicio, data_fim, timezone.localdate())
    anterior = inicio_do_periodo_anterior(inicio, fim)
    filtros = {
        "data_inicio": inicio.isoformat(),
        "data_fim": fim.isoformat(),
        "periodo_anterior_inicio": anterior.isoformat(),
        "dre": dre,
    }

    chave = _chave_cache(inicio, fim, dre)
    cacheado: dict[str, Any] | None = cache.get(chave)
    if cacheado is not None:
        return cacheado

    filtro: handler.Filtro = {
        "inicio": inicio,
        "fim": fim,
        "anterior": anterior,
        "dre": dre,
    }
    inicio_coleta = time.monotonic()
    try:
        contrato = _contrato(
            filtros,
            atualizado_em=timezone.now().isoformat(),
            dres=handler.obter_dres(),
            usuarios=handler.obter_usuarios(),
            propostas=handler.obter_propostas(filtro),
            inscricoes=handler.obter_inscricoes(filtro),
        )
    except psycopg.Error:
        logger.exception("Falha ao coletar métricas do Conecta Formação")
        return _contrato(
            filtros,
            atualizado_em=None,
            dres=None,
            usuarios=None,
            propostas=None,
            inscricoes=None,
        )

    logger.info(
        "Métricas do Conecta Formação coletadas em %.0f ms "
        "(inicio=%s, fim=%s, dre=%s)",
        (time.monotonic() - inicio_coleta) * 1000,
        inicio,
        fim,
        dre,
    )
    cache.set(chave, contrato, CACHE_TTL_SEGUNDOS)
    return contrato
