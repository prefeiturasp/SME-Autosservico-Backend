"""Consultas SQL de leitura no banco do SIGLA.

Levantadas no discovery de contrato do SIGLA. O SIGLA é um conjunto de
microsserviços Django, mas todos gravam no mesmo banco (``db_sigla``,
schema ``public``), então os cruzamentos entre domínios são ``join`` por
UUID.

A coluna ``esta_ativo`` só existe nas tabelas ``candidatos_*`` e em
``processos_convocacao``; as tabelas do MS-Escolha e do MS-Relatórios não
têm exclusão lógica.

Candidatos e escolhas seguem as mesmas regras da extração de dados do
próprio SIGLA (``/extracao-dados/``), para o painel bater com a tela de
extração: habilitados contam todos os registros, sem excluir eliminados.
"""

# --- MS-ProcessosConvocacao -----------------------------------------------

# "Criadas" conta todos os processos ativos, inclusive ``PENDENTE`` e
# ``CANCELADO``. ``FINALIZADO`` aparece como "Concluído" no SIGLA.
CONVOCACAO_STATUS = """
select
    count(*) as criadas,
    count(*) filter (where status = 'EM_ANDAMENTO') as em_andamento,
    count(*) filter (where status = 'FINALIZADO') as finalizadas
from processos_convocacao
where esta_ativo
"""

# --- MS-Candidatos --------------------------------------------------------

# Lista específica = listas paralelas à GERAL (PCD e NNA).
CANDIDATOS = """
select
    count(*) as habilitados,
    count(*) filter (where foi_convocado) as convocados,
    count(*) filter (where categoria_efetiva in ('PCD', 'NNA'))
        as lista_especifica
from candidatos_concursocandidato
"""

# Estado atual do candidato: convocação revertida some, reconvocação conta
# uma vez só (no ano da última ``data_convocacao``).
CONVOCACOES_POR_CONCURSO = """
select concurso_nome as label, count(*) as total
from candidatos_concursocandidato
where foi_convocado
group by 1
"""

CONVOCACOES_POR_CARGO = """
select descricao_cargo as label, count(*) as total
from candidatos_concursocandidato
where foi_convocado
group by 1
"""

CONVOCACOES_POR_ANO = """
select extract(year from data_convocacao)::int as ano, count(*) as total
from candidatos_concursocandidato
where foi_convocado
    and data_convocacao is not null
group by 1
order by 1 desc
"""

# --- MS-ProcessosConcursos ------------------------------------------------

# Vagas autorizadas para nomeação em Diário Oficial (não são candidatos).
AUTORIZACOES_PUBLICADAS = """
select coalesce(sum(autorizacoes), 0) as total
from autorizacoes_publicadas
where data_autorizacao is not null
"""

# --- MS-Escolha -----------------------------------------------------------

# Mesma base da extração: escolhas com candidato. ``com_vaga`` alimenta o
# percentual de vagas preenchidas (regra de ``agregar_escolhas_por_dre``).
ESCOLHAS_POR_SITUACAO = """
select
    count(*) filter (where situacao = 'escolha') as escolha,
    count(*) filter (where situacao = 'nao-escolha') as nao_escolha,
    count(*) filter (where situacao = 'reconvocacao') as reconvocacao,
    count(*) filter (
        where situacao = 'escolha' and vaga_escola_id is not null
    ) as escolha_com_vaga
from escolhas
where candidato_uuid is not null
"""

# Escolhas feitas em processos abertos para cumprir decisão judicial.
ESCOLHAS_ACAO_JUDICIAL = """
select count(*) as total
from escolhas e
join processos_convocacao p on p.uuid = e.processo_uuid
where p.tipo_escolha = 'MANDADO_JUDICIAL'
"""

# Preenchidas = total menos restantes: quando o candidato escolhe, o SIGLA
# só decrementa ``*_restantes``. Disponíveis = vagas ofertadas no processo
# (``*_utilizadas`` da etapa de seleção, ou o total quando não houve
# seleção), só das vagas checadas, como a listagem de vagas do SIGLA.
VAGAS = """
select
    coalesce(sum(vagas_definitivas + vagas_precarias), 0) as importadas,
    coalesce(
        sum(vagas_definitivas_restantes + vagas_precarias_restantes), 0
    ) as restantes,
    coalesce(
        sum(
            coalesce(vagas_definitivas_utilizadas, vagas_definitivas)
            + coalesce(vagas_precarias_utilizadas, vagas_precarias)
        ) filter (where esta_checada),
        0
    ) as disponiveis
from vagas_escolas
"""

# A DRE só existe a partir da escolha (vaga -> escola -> DRE).
ESCOLHAS_POR_DRE = """
select d.nome as label, count(*) as total
from escolhas e
join vagas_escolas v on v.id = e.vaga_escola_id
join escolas es on es.id = v.escola_id
join dres d on d.id = es.dre_id
where e.situacao = 'escolha'
group by 1
"""

# --- MS-Relatórios --------------------------------------------------------

# Cada geração grava uma linha, inclusive a prévia em HTML.
RELATORIOS_POR_TIPO = """
select tipo as label, count(*) as total
from relatorios
group by 1
"""
