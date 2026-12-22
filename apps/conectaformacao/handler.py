"""Handlers dos dados do Conecta Formação.

Cada função consulta o banco (``client``), interpreta as linhas
(``parser``) e monta o bloco do contrato (``mapper``).
"""

from typing import Any

from apps.conectaformacao import client
from apps.conectaformacao import mapper
from apps.conectaformacao import parser
from apps.conectaformacao import queries

# Parâmetros das consultas recortadas: ``inicio``, ``fim`` e ``anterior``
# (date) e ``dre`` (código EOL ou None). Ver ``queries``.
Filtro = dict[str, Any]

_CAMPOS_USUARIOS = ("acessaram_30_dias", "cadastrados")


def obter_dres() -> list[dict[str, str]]:
    """Lista as DREs para o filtro da tela."""
    return mapper.mapear_dres(
        parser.parse_dres(client.consultar(queries.DRES))
    )


def obter_usuarios() -> dict[str, int]:
    """Coleta e monta o bloco ``usuarios`` do contrato."""
    return mapper.mapear_usuarios(
        parser.parse_inteiros(
            client.consultar(queries.USUARIOS), _CAMPOS_USUARIOS
        )
    )


def obter_propostas(filtro: Filtro) -> dict[str, Any]:
    """Coleta e monta o bloco ``propostas`` do contrato."""
    return mapper.mapear_propostas(
        parser.parse_por_situacao(
            client.consultar(queries.PROPOSTAS_POR_SITUACAO, filtro)
        )
    )


def obter_inscricoes(filtro: Filtro) -> dict[str, Any]:
    """Coleta e monta o bloco ``inscricoes`` do contrato."""
    return mapper.mapear_inscricoes(
        parser.parse_por_situacao(
            client.consultar(queries.INSCRICOES_POR_SITUACAO, filtro)
        )
    )
