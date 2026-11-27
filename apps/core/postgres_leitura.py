"""Leitura somente-leitura de bancos PostgreSQL de sistemas externos."""

import time
from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit
from urllib.parse import urlunsplit

import psycopg
from psycopg.rows import dict_row

_TENTATIVAS_PADRAO = 3
_BACKOFF_BASE_SEGUNDOS = 0.5

# Abaixo dos 30s do gunicorn e da task do BFF: o próprio PostgreSQL cancela
# a consulta, em vez de ela seguir rodando no banco depois que o worker
# morre.
STATEMENT_TIMEOUT_MS = 20_000

# Aplicado dentro da transação, e não como ``options`` na conexão: poolers
# como o PgBouncer recusam parâmetros de inicialização
# (``unsupported startup parameter in options``). Com ``is_local = true``
# o valor vale só para a transação da consulta.
_DEFINIR_STATEMENT_TIMEOUT = "select set_config('statement_timeout', %s, true)"


def _dsn_sem_parametros_quebrados(dsn: str) -> str:
    """Descarta da query string da DSN os parâmetros sem ``=``.

    Ferramentas de deploy que separam ``CHAVE=VALOR`` em todo ``=`` cortam a
    DSN no ``=`` do primeiro parâmetro (``...?sslmode``), e o psycopg recusa
    a URL inteira. O formato ``chave=valor`` (sem ``://``) passa intacto.
    """
    if "://" not in dsn:
        return dsn
    partes = urlsplit(dsn)
    query = "&".join(p for p in partes.query.split("&") if "=" in p)
    return urlunsplit(partes._replace(query=query))


def executar_consulta_leitura(
    connection_string: str,
    query: str,
    params: tuple[Any, ...] | Mapping[str, Any] = (),
    tentativas: int = _TENTATIVAS_PADRAO,
) -> list[dict[str, Any]]:
    """Executa uma consulta somente-leitura, com retry e backoff.

    A sessão é aberta em ``read_only``: mesmo que o usuário do banco tenha
    permissão de escrita, o PostgreSQL recusa qualquer escrita.

    Consulta cancelada pelo ``statement_timeout`` não é retentada: repetir
    uma consulta lenta só dobraria a carga no banco.
    """
    ultimo_erro: psycopg.OperationalError | None = None
    for tentativa in range(1, tentativas + 1):
        try:
            with (
                psycopg.connect(
                    _dsn_sem_parametros_quebrados(connection_string),
                    row_factory=dict_row,
                ) as conexao,
                conexao.cursor() as cursor,
            ):
                conexao.read_only = True
                cursor.execute(
                    _DEFINIR_STATEMENT_TIMEOUT, (str(STATEMENT_TIMEOUT_MS),)
                )
                cursor.execute(query, params)
                return cursor.fetchall()
        except psycopg.errors.QueryCanceled:
            raise
        except psycopg.OperationalError as erro:
            ultimo_erro = erro
            if tentativa < tentativas:
                atraso = _BACKOFF_BASE_SEGUNDOS * 2 ** (tentativa - 1)
                time.sleep(atraso)
    raise ultimo_erro  # type: ignore[misc]
