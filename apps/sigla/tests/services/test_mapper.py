"""Testes das regras do mapper do SIGLA."""

import pytest

from apps.sigla import mapper

_ESCOLHAS = {
    "escolha": 10,
    "nao_escolha": 5,
    "reconvocacao": 3,
    "escolha_com_vaga": 8,
}


class TestNomeCurtoDre:
    @pytest.mark.parametrize(
        ("nome", "esperado"),
        [
            ("DIRETORIA REGIONAL DE EDUCACAO BUTANTA", "Butantã"),
            ("DIRETORIA REGIONAL DE EDUCAÇÃO SAO MATEUS", "São Mateus"),
            ("DRE - CAPELA DO SOCORRO", "Capela do Socorro"),
            ("  dre   freguesia / brasilandia ", "Freguesia/Brasilândia"),
            ("DIRETORIA REGIONAL DE EDUCACAO NOVA DRE", "Nova Dre"),
            ("DIRETORIA REGIONAL DE EDUCACAO", "Não informado"),
            ("", "Não informado"),
        ],
    )
    def test_nome_curto(self, nome: str, esperado: str) -> None:
        assert mapper.nome_curto_dre(nome) == esperado


class TestCandidatos:
    def test_pendentes_nao_ficam_negativos(self) -> None:
        candidatos = {
            "habilitados": 20,
            "convocados": 10,
        }

        bloco = mapper.mapear_candidatos(candidatos, _ESCOLHAS, 0)

        assert bloco["pendentes_escolha"] == 0

    def test_nao_convocados_sao_habilitados_menos_convocados(self) -> None:
        candidatos = {"habilitados": 13177, "convocados": 786}

        bloco = mapper.mapear_candidatos(candidatos, _ESCOLHAS, 0)

        assert bloco["nao_convocados"] == 12391


class TestEscolhas:
    def test_sem_vagas_o_percentual_e_zero(self) -> None:
        bloco = mapper.mapear_escolhas(_ESCOLHAS, 0, 0)

        assert bloco["percentual_vagas_preenchidas"] == pytest.approx(0.0)

    def test_percentual_usa_escolhas_com_vaga(self) -> None:
        bloco = mapper.mapear_escolhas(_ESCOLHAS, 1, 32)

        assert bloco["percentual_vagas_preenchidas"] == pytest.approx(25.0)
        assert bloco["alteradas_acao_judicial"] == 1


class TestGestao:
    def test_rotulos_que_viram_o_mesmo_nome_sao_somados(self) -> None:
        bloco = mapper.mapear_gestao(
            por_concurso={"": 1},
            por_cargo={},
            por_ano=[],
            por_dre={
                "DIRETORIA REGIONAL DE EDUCACAO PENHA": 2,
                "DRE PENHA": 1,
            },
        )

        assert bloco == {
            "convocacoes_por_concurso": [
                {"label": "Não informado", "value": 1}
            ],
            "convocacoes_por_cargo": [],
            "convocacoes_por_ano": [],
            "escolhas_por_dre": [{"label": "Penha", "value": 3}],
        }


class TestRelatorios:
    def test_sem_relatorios_todos_os_tipos_zerados(self) -> None:
        bloco = mapper.mapear_relatorios({})

        assert bloco["total_gerados"] == 0
        assert len(bloco["gerados_por_tipo"]) == len(mapper.TIPOS_RELATORIO)
        assert all(item["value"] == 0 for item in bloco["gerados_por_tipo"])

    def test_tipo_vazio_vira_nao_informado(self) -> None:
        bloco = mapper.mapear_relatorios({"": 2})

        assert bloco["gerados_por_tipo"][-1] == {
            "tipo": "",
            "label": "Não informado",
            "value": 2,
        }
