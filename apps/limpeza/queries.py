"""Consultas SQL de leitura no banco do Limpeza.

Levantadas e validadas em homologação no discovery de contrato do Limpeza
(AB#158716). Ocorrência removida (``data_hora_remocao`` preenchida) fica
fora de todos os indicadores. Sem recorte de período, exceto os valores
pagos, que são mensais.
"""

# Fechamento é a ocorrência encerrada. "Atendido" é o encerramento sem
# desconto, a mesma regra da exportação de ocorrências do sistema.
FECHAMENTOS = """
select
    count(*) as total,
    count(*) filter (
        where flag_encerramento_automatico and not flag_gerar_desconto
    ) as automatico_atendido,
    count(*) filter (
        where flag_encerramento_automatico and flag_gerar_desconto
    ) as automatico_nao_atendido,
    count(*) filter (
        where not flag_encerramento_automatico and not flag_gerar_desconto
    ) as fiscal_atendido,
    count(*) filter (
        where not flag_encerramento_automatico and flag_gerar_desconto
    ) as fiscal_nao_atendido
from ocorrencia
where data_hora_final is not null
    and data_hora_remocao is null
"""

# Conta as ocorrências abertas e as encerradas.
OCORRENCIAS_POR_PRESTADOR = """
select ps.razao_social as prestador, count(*) as ocorrencias
from ocorrencia o
join prestador_servico ps using (id_prestador_servico)
where o.data_hora_remocao is null
group by ps.id_prestador_servico, ps.razao_social
order by ocorrencias desc, prestador
"""

# O sistema não registra pagamento: o valor é o líquido do boletim de
# medição. O boletim só é gerado depois que o mês termina, então o mês de
# referência é o último que tem boletim.
VALORES_PAGOS_NO_MES = """
with referencia as (
    select ano, mes
    from relatorio_gerencial
    order by ano desc, mes desc
    limit 1
)
select
    rg.ano,
    rg.mes,
    ps.razao_social as prestador,
    sum(rg.valor_liquido) as valor
from relatorio_gerencial rg
join referencia using (ano, mes)
join prestador_servico ps using (id_prestador_servico)
group by rg.ano, rg.mes, ps.id_prestador_servico, ps.razao_social
order by valor desc, prestador
"""

# "Termo do contrato" é o código do contrato; a vigência é a data final.
CONTRATOS = """
select
    c.codigo as termo,
    ps.razao_social as prestador,
    c.data_final as vigencia
from contrato c
join prestador_servico ps using (id_prestador_servico)
where c.flag_ativo
order by c.data_final desc, c.codigo
"""
