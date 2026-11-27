"""Testes dos blocos do contrato do SIGLA, do banco ao mapper."""

from apps.sigla import handler
from apps.sigla.tests.conftest import Banco


class TestConvocacao:
    def test_status_geral(self, banco: Banco) -> None:
        assert handler.obter_convocacao() == {
            "criadas": 49,
            "em_andamento": 24,
            "finalizadas": 2,
        }


class TestCandidatos:
    def test_status_geral(self, banco: Banco) -> None:
        # Pendentes = 786 convocados - 125 - 39 - 53.
        assert handler.obter_candidatos() == {
            "habilitados": 13177,
            "convocados": 786,
            "reconvocados": 53,
            "realizaram_escolha": 125,
            "nao_realizaram_escolha": 39,
            "pendentes_escolha": 569,
            "autorizacoes_publicadas": 998,
            "lista_especifica": 2339,
        }


class TestVagas:
    def test_fluxo_de_vagas(self, banco: Banco) -> None:
        assert handler.obter_vagas() == {
            "importadas": 4924,
            "disponiveis": 4926,
            "preenchidas": 103,
            "remanescentes": 4821,
        }


class TestEscolhas:
    def test_status_geral_e_percentual(self, banco: Banco) -> None:
        # Percentual = 125 escolhas com vaga / 4.924 vagas importadas.
        assert handler.obter_escolhas() == {
            "realizadas": 125,
            "nao_realizadas": 39,
            "alteradas_acao_judicial": 0,
            "percentual_vagas_preenchidas": 2.5,
        }


class TestGestao:
    def test_tabelas(self, banco: Banco) -> None:
        assert handler.obter_gestao() == {
            "convocacoes_por_concurso": [
                {"label": "Concurso de Exemplo 3", "value": 126},
                {"label": "ACESSO DIRETOR DE ESCOLA N04 210322", "value": 14},
                {"label": "Não informado", "value": 2},
            ],
            "convocacoes_por_cargo": [
                {"label": "PROFESSOR DE EDUCACAO INFANTIL", "value": 786}
            ],
            "convocacoes_por_ano": [
                {"label": "2026", "value": 700},
                {"label": "2025", "value": 86},
            ],
            "escolhas_por_dre": [
                {"label": "Butantã", "value": 70},
                {"label": "Jaçanã/Tremembé", "value": 5},
                {"label": "São Miguel", "value": 3},
            ],
        }


class TestRelatorios:
    def test_todos_os_tipos_na_ordem_do_mockup(self, banco: Banco) -> None:
        bloco = handler.obter_relatorios()

        assert bloco["total_gerados"] == 80
        assert bloco["total_downloads"] is None
        assert bloco["por_formato"] is None
        assert [item["tipo"] for item in bloco["gerados_por_tipo"]] == [
            "LAUDA_VAGAS",
            "RELACAO_VAGAS",
            "LAUDA_CONVOCACAO",
            "SUMULA_RECONVOCACAO",
            "SUMULA_ESCOLHAS",
            "SUMULA_NAO_ESCOLHAS",
            "LISTAGEM_ESCOLHAS_DRES",
            "RESULTADO_ESCOLHA",
            "ATA_ESCOLHA",
            "LISTA_CANDIDATOS_SESSAO",
            "TIPO_NOVO",
        ]
        assert bloco["gerados_por_tipo"][0] == {
            "tipo": "LAUDA_VAGAS",
            "label": "Laudas de Vagas",
            "value": 72,
        }
        assert bloco["gerados_por_tipo"][1]["value"] == 0
        assert bloco["gerados_por_tipo"][-1] == {
            "tipo": "TIPO_NOVO",
            "label": "TIPO_NOVO",
            "value": 1,
        }
