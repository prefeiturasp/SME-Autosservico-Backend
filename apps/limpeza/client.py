"""Cliente de leitura do banco do Limpeza."""

from collections.abc import Mapping
from typing import Any

from django.conf import settings

from apps.core.postgres_leitura import executar_consulta_leitura

Params = tuple[Any, ...] | Mapping[str, Any]


def consultar(query: str, params: Params = ()) -> list[dict[str, Any]]:
    """Executa uma consulta somente-leitura no banco do Limpeza."""
    return executar_consulta_leitura(settings.LIMPEZA_DSN, query, params)
