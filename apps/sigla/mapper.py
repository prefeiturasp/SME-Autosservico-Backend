"""Mapper dos dados do SIGLA para o contrato de entrega ao BFF."""

import re
from typing import Any

NAO_INFORMADO = "Não informado"

# "DIRETORIA REGIONAL DE EDUCACAO BUTANTA" ou "DRE BUTANTA" -> "BUTANTA",
# a mesma chave curta que o SIGLA usa no comparativo da extração. Os espaços
# já chegam colapsados (um só entre palavras), então a regex usa espaço
# literal, sem quantificadores encadeados que causam backtracking.
_PREFIXO_DRE = re.compile(
    r"^(?:DIRETORIA REGIONAL DE EDUCA[CÇ][AÃ]O|DRE)(?: ?- ?| )?",
    re.IGNORECASE,
)
_PARTICULAS = frozenset({"de", "do", "da", "dos", "das", "e"})

# O SIGLA grava o nome da DRE sem acento; o painel exibe com acento.
_NOMES_DRE = {
    "BUTANTA": "Butantã",
    "CAMPO LIMPO": "Campo Limpo",
    "CAPELA DO SOCORRO": "Capela do Socorro",
    "FREGUESIA/BRASILANDIA": "Freguesia/Brasilândia",
    "GUAIANASES": "Guaianases",
    "IPIRANGA": "Ipiranga",
    "ITAQUERA": "Itaquera",
    "JACANA/TREMEMBE": "Jaçanã/Tremembé",
    "PENHA": "Penha",
    "PIRITUBA/JARAGUA": "Pirituba/Jaraguá",
    "SANTO AMARO": "Santo Amaro",
    "SAO MATEUS": "São Mateus",
    "SAO MIGUEL": "São Miguel",
}

# ``relatorios.tipo`` -> rótulo do painel, na ordem do mockup.
TIPOS_RELATORIO = {
    "LAUDA_VAGAS": "Laudas de Vagas",
    "RELACAO_VAGAS": "Relatório de Vagas",
    "LAUDA_CONVOCACAO": "Laudas de Convocação",
    "SUMULA_RECONVOCACAO": "Súmulas de Reconvocados",
    "SUMULA_ESCOLHAS": "Súmulas de Escolhas",
    "SUMULA_NAO_ESCOLHAS": "Súmulas de Não Escolhas",
    "LISTAGEM_ESCOLHAS_DRES": "Listagem de Escolhas por DRE",
    "RESULTADO_ESCOLHA": "Resultados de Escolha de Vagas",
    "ATA_ESCOLHA": "Atas de Escolha",
    "LISTA_CANDIDATOS_SESSAO": "Listas de Candidatos por Sessão",
}


def _titulo(texto: str) -> str:
    """Title case, com partículas (de, do, da...) em minúsculas."""
    palavras = texto.lower().split()
    return " ".join(
        palavra if indice and palavra in _PARTICULAS else palavra.title()
        for indice, palavra in enumerate(palavras)
    )


def nome_curto_dre(nome: str) -> str:
    """Nome curto da DRE, com acento, como o painel exibe.

    DRE fora da lista conhecida sai em title case, sem acento.
    """
    chave = _PREFIXO_DRE.sub("", " ".join(nome.split())).strip().upper()
    # "FREGUESIA / BRASILANDIA" -> "FREGUESIA/BRASILANDIA".
    chave = "/".join(parte.strip() for parte in chave.split("/"))
    if not chave:
        return NAO_INFORMADO
    return _NOMES_DRE.get(chave, _titulo(chave))


def _itens(contagens: dict[str, int]) -> list[dict[str, Any]]:
    """``rótulo -> total`` em itens ``{label, value}``, desc.

    Rótulo vazio vira "Não informado".
    """
    agrupado: dict[str, int] = {}
    for label, value in contagens.items():
        rotulo = label or NAO_INFORMADO
        agrupado[rotulo] = agrupado.get(rotulo, 0) + value
    return [
        {"label": label, "value": value}
        for label, value in sorted(
            agrupado.items(), key=lambda item: (-item[1], item[0])
        )
    ]


def percentual(valor: int, total: int) -> float:
    """Percentual com uma casa; sem total, ``0.0`` (como o SIGLA)."""
    return round(valor / total * 100, 1) if total else 0.0


def mapear_convocacao(status: dict[str, int]) -> dict[str, int]:
    """Monta o bloco ``convocacao``."""
    return {
        "criadas": status["criadas"],
        "em_andamento": status["em_andamento"],
        "finalizadas": status["finalizadas"],
    }


def mapear_candidatos(
    candidatos: dict[str, int],
    escolhas: dict[str, int],
    autorizacoes_publicadas: int,
) -> dict[str, int]:
    """Monta o bloco ``candidatos``.

    Pendentes = convocados menos escolha, não escolha e reconvocação, sem
    ficar negativo (``_calcular_pendentes`` da extração do SIGLA). Não
    convocados = habilitados que ainda não foram convocados, como no
    indicador da extração do SIGLA.
    """
    pendentes = (
        candidatos["convocados"]
        - escolhas["escolha"]
        - escolhas["nao_escolha"]
        - escolhas["reconvocacao"]
    )
    return {
        "habilitados": candidatos["habilitados"],
        "convocados": candidatos["convocados"],
        "reconvocados": escolhas["reconvocacao"],
        "realizaram_escolha": escolhas["escolha"],
        "nao_realizaram_escolha": escolhas["nao_escolha"],
        "pendentes_escolha": max(pendentes, 0),
        "autorizacoes_publicadas": autorizacoes_publicadas,
        "nao_convocados": candidatos["habilitados"] - candidatos["convocados"],
    }


def mapear_vagas(vagas: dict[str, int]) -> dict[str, int]:
    """Monta o bloco ``vagas``."""
    return {
        "importadas": vagas["importadas"],
        "disponiveis": vagas["disponiveis"],
        "preenchidas": vagas["importadas"] - vagas["restantes"],
        "remanescentes": vagas["restantes"],
    }


def mapear_escolhas(
    escolhas: dict[str, int], acao_judicial: int, vagas_importadas: int
) -> dict[str, Any]:
    """Monta o bloco ``escolhas``.

    O percentual segue a regra do SIGLA: escolhas com vaga sobre as vagas
    importadas, e não as vagas baixadas do bloco ``vagas``.
    """
    return {
        "realizadas": escolhas["escolha"],
        "nao_realizadas": escolhas["nao_escolha"],
        "alteradas_acao_judicial": acao_judicial,
        "percentual_vagas_preenchidas": percentual(
            escolhas["escolha_com_vaga"], vagas_importadas
        ),
    }


def mapear_gestao(
    *,
    por_concurso: dict[str, int],
    por_cargo: dict[str, int],
    por_ano: list[tuple[int, int]],
    por_dre: dict[str, int],
) -> dict[str, list[dict[str, Any]]]:
    """Monta o bloco ``gestao``.

    O ano sai como texto, para manter o contrato ``{label, value}`` do
    frontend; a ordem é do ano mais recente para o mais antigo.
    """
    dres: dict[str, int] = {}
    for nome, total in por_dre.items():
        rotulo = nome_curto_dre(nome)
        dres[rotulo] = dres.get(rotulo, 0) + total
    return {
        "convocacoes_por_concurso": _itens(por_concurso),
        "convocacoes_por_cargo": _itens(por_cargo),
        "convocacoes_por_ano": [
            {"label": str(ano), "value": total} for ano, total in por_ano
        ],
        "escolhas_por_dre": _itens(dres),
    }


def mapear_relatorios(por_tipo: dict[str, int]) -> dict[str, Any]:
    """Monta o bloco ``relatorios``.

    Os 10 tipos saem sempre, na ordem do mockup, mesmo zerados; tipo novo
    no SIGLA entra no fim com o próprio código como rótulo. Downloads e
    formato ficam nulos: o SIGLA não grava o formato nem separa a prévia
    do download.
    """
    gerados = [
        {"tipo": tipo, "label": label, "value": por_tipo.get(tipo, 0)}
        for tipo, label in TIPOS_RELATORIO.items()
    ]
    gerados += [
        {"tipo": tipo, "label": tipo or NAO_INFORMADO, "value": total}
        for tipo, total in sorted(por_tipo.items())
        if tipo not in TIPOS_RELATORIO
    ]
    return {
        "gerados_por_tipo": gerados,
        "total_gerados": sum(por_tipo.values()),
        "total_downloads": None,
        "por_formato": None,
    }
