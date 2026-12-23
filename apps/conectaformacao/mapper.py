"""Mapper dos dados do Conecta Formação para o contrato de entrega ao BFF."""

from typing import Any

# Situações do próprio sistema (enums ``SituacaoInscricao`` e
# ``SituacaoProposta`` do SME-Conecta-Formacao), na ordem do código.
SITUACOES_INSCRICAO = {
    1: "Confirmada",
    2: "Enviada",
    3: "Aguardando análise",
    4: "Cancelada",
    5: "Em espera",
    6: "Transferida",
}

SITUACOES_PROPOSTA = {
    1: "Publicada",
    2: "Rascunho",
    3: "Cadastrada",
    4: "Aguardando análise da DF",
    5: "Aguardando análise da gestão",
    6: "Desfavorável",
    7: "Devolvida",
    8: "Alterando",
    9: "Aprovada",
    10: "Aguardando análise do Parecerista",
    11: "Aguardando análise do parecer pela DF",
    12: "Análise do parecer pela área promotora",
    13: "Recusada",
    14: "Aguardando reanálise do Parecerista",
    15: "Aguardando validação final pela DF",
}


def mapear_usuarios(totais: dict[str, int]) -> dict[str, int]:
    """Monta o bloco ``usuarios``."""
    return {
        "acessaram_30_dias": totais["acessaram_30_dias"],
        "cadastrados": totais["cadastrados"],
    }


def _mapear_bloco(
    linhas: list[dict[str, Any]], descricoes: dict[int, str]
) -> dict[str, Any]:
    """Soma os totais e distribui o período pelas situações.

    A lista traz todas as situações conhecidas, inclusive as zeradas, na
    ordem do código. Situação que o sistema criar depois entra no fim, para
    a soma continuar fechando com o total. Registro sem situação conta só
    nos totais.
    """
    no_periodo = {
        linha["situacao"]: linha["periodo"]
        for linha in linhas
        if linha["situacao"] is not None
    }
    novas = sorted(s for s in no_periodo if s not in descricoes)
    return {
        "periodo": sum(linha["periodo"] for linha in linhas),
        "periodo_anterior": sum(linha["periodo_anterior"] for linha in linhas),
        "historico": sum(linha["historico"] for linha in linhas),
        "por_situacao": [
            {
                "situacao": situacao,
                "descricao": descricoes.get(situacao, f"Situação {situacao}"),
                "quantidade": no_periodo.get(situacao, 0),
            }
            for situacao in [*descricoes, *novas]
        ],
    }


def mapear_propostas(linhas: list[dict[str, Any]]) -> dict[str, Any]:
    """Monta o bloco ``propostas``."""
    return _mapear_bloco(linhas, SITUACOES_PROPOSTA)


def mapear_inscricoes(linhas: list[dict[str, Any]]) -> dict[str, Any]:
    """Monta o bloco ``inscricoes``."""
    return _mapear_bloco(linhas, SITUACOES_INSCRICAO)


def mapear_dres(dres: list[dict[str, str]]) -> list[dict[str, str]]:
    """Monta a lista ``dres``, as opções do filtro da tela."""
    return [
        {
            "codigo": dre["codigo"],
            "abreviacao": dre["abreviacao"],
            "nome": dre["nome"],
        }
        for dre in dres
    ]
