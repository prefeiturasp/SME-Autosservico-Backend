"""Testes do mapper dos dados do Conecta Formação."""

from apps.conectaformacao import mapper


def _linha(situacao, periodo, anterior, historico):
    return {
        "situacao": situacao,
        "periodo": periodo,
        "periodo_anterior": anterior,
        "historico": historico,
    }


class TestMapper:
    def test_mapear_usuarios(self) -> None:
        assert mapper.mapear_usuarios(
            {"acessaram_30_dias": 3, "cadastrados": 9}
        ) == {"acessaram_30_dias": 3, "cadastrados": 9}

    def test_bloco_soma_os_totais_e_lista_todas_as_situacoes(self) -> None:
        bloco = mapper.mapear_inscricoes(
            [
                _linha(3, 2446, 5, 2446),
                _linha(4, 18, 1, 19),
                _linha(1, 3, 0, 4),
            ]
        )

        assert bloco["periodo"] == 2467
        assert bloco["periodo_anterior"] == 6
        assert bloco["historico"] == 2469
        # As seis situações vêm sempre, na ordem do código, mesmo zeradas.
        assert [s["situacao"] for s in bloco["por_situacao"]] == [
            1,
            2,
            3,
            4,
            5,
            6,
        ]
        assert bloco["por_situacao"][0] == {
            "situacao": 1,
            "descricao": "Confirmada",
            "quantidade": 3,
        }
        assert bloco["por_situacao"][4] == {
            "situacao": 5,
            "descricao": "Em espera",
            "quantidade": 0,
        }

    def test_soma_das_situacoes_fecha_com_o_periodo(self) -> None:
        bloco = mapper.mapear_propostas(
            [_linha(1, 20, 0, 20), _linha(2, 2, 0, 5), _linha(11, 1, 0, 1)]
        )

        assert len(bloco["por_situacao"]) == 15
        assert (
            sum(s["quantidade"] for s in bloco["por_situacao"])
            == bloco["periodo"]
            == 23
        )
        assert bloco["por_situacao"][10]["descricao"] == (
            "Aguardando análise do parecer pela DF"
        )

    def test_situacao_fora_da_lista_entra_no_fim(self) -> None:
        bloco = mapper.mapear_inscricoes([_linha(99, 2, 0, 2)])

        assert bloco["periodo"] == 2
        assert bloco["por_situacao"][-1] == {
            "situacao": 99,
            "descricao": "Situação 99",
            "quantidade": 2,
        }

    def test_situacao_nula_conta_so_nos_totais(self) -> None:
        bloco = mapper.mapear_propostas([_linha(None, 1, 0, 1)])

        assert bloco["periodo"] == 1
        assert sum(s["quantidade"] for s in bloco["por_situacao"]) == 0

    def test_mapear_dres(self) -> None:
        dres = [{"codigo": "108100", "abreviacao": "DRE - BT", "nome": "BT"}]

        assert mapper.mapear_dres(dres) == dres
