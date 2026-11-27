"""Handlers dos dados do SIGLA.

Cada função consulta o banco (``client``), interpreta as linhas
(``parser``) e monta um bloco do contrato (``mapper``). Os blocos são
independentes entre si, para que a falha de um não derrube os demais.
"""

from typing import Any

from apps.sigla import client
from apps.sigla import mapper
from apps.sigla import parser
from apps.sigla import queries

_CAMPOS_ESCOLHAS = (
    "escolha",
    "nao_escolha",
    "reconvocacao",
    "escolha_com_vaga",
)
_CAMPOS_VAGAS = ("importadas", "restantes", "disponiveis")


def _escolhas_por_situacao() -> dict[str, int]:
    """Contagem de escolhas por situação."""
    return parser.parse_inteiros(
        client.consultar(queries.ESCOLHAS_POR_SITUACAO), _CAMPOS_ESCOLHAS
    )


def _vagas() -> dict[str, int]:
    """Totais de vagas importadas, restantes e disponíveis."""
    return parser.parse_inteiros(
        client.consultar(queries.VAGAS), _CAMPOS_VAGAS
    )


def _total(query: str) -> int:
    """Lê o ``total`` da linha única de uma consulta."""
    return parser.parse_inteiros(client.consultar(query), ("total",))["total"]


def obter_convocacao() -> dict[str, int]:
    """Coleta e monta o bloco ``convocacao``."""
    return mapper.mapear_convocacao(
        parser.parse_inteiros(
            client.consultar(queries.CONVOCACAO_STATUS),
            ("criadas", "em_andamento", "finalizadas"),
        )
    )


def obter_candidatos() -> dict[str, int]:
    """Coleta e monta o bloco ``candidatos``."""
    return mapper.mapear_candidatos(
        parser.parse_inteiros(
            client.consultar(queries.CANDIDATOS),
            ("habilitados", "convocados", "lista_especifica"),
        ),
        _escolhas_por_situacao(),
        _total(queries.AUTORIZACOES_PUBLICADAS),
    )


def obter_vagas() -> dict[str, int]:
    """Coleta e monta o bloco ``vagas``."""
    return mapper.mapear_vagas(_vagas())


def obter_escolhas() -> dict[str, Any]:
    """Coleta e monta o bloco ``escolhas``."""
    return mapper.mapear_escolhas(
        _escolhas_por_situacao(),
        _total(queries.ESCOLHAS_ACAO_JUDICIAL),
        _vagas()["importadas"],
    )


def obter_gestao() -> dict[str, list[dict[str, Any]]]:
    """Coleta e monta o bloco ``gestao``."""
    return mapper.mapear_gestao(
        por_concurso=parser.parse_contagem(
            client.consultar(queries.CONVOCACOES_POR_CONCURSO)
        ),
        por_cargo=parser.parse_contagem(
            client.consultar(queries.CONVOCACOES_POR_CARGO)
        ),
        por_ano=parser.parse_por_ano(
            client.consultar(queries.CONVOCACOES_POR_ANO)
        ),
        por_dre=parser.parse_contagem(
            client.consultar(queries.ESCOLHAS_POR_DRE)
        ),
    )


def obter_relatorios() -> dict[str, Any]:
    """Coleta e monta o bloco ``relatorios``."""
    return mapper.mapear_relatorios(
        parser.parse_contagem(client.consultar(queries.RELATORIOS_POR_TIPO))
    )
