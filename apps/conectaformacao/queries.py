"""Consultas SQL de leitura no banco do Conecta Formação.

Levantadas e validadas em homologação no discovery de contrato do Conecta
Formação (AB#159858). Registro com exclusão lógica (``excluido``) fica fora
de todos os indicadores.

Propostas e inscrições usam o mesmo recorte: ``[inicio, fim)`` pela data de
criação, e o período anterior ``[anterior, inicio)``. Cada consulta devolve
uma linha por situação; os totais dos cards são a soma dessas linhas, então
a distribuição por situação sempre fecha com o total.

O ``%(nome)s::tipo`` tem cast explícito porque o psycopg 3 manda o
parâmetro sem tipo, e o PostgreSQL não infere o tipo de um ``NULL`` em
``is null``.
"""

# O sistema só guarda o último login de cada usuário, sobrescrito a cada
# acesso: não há histórico, então o recorte é sempre "últimos 30 dias". Sem
# filtro de DRE, porque a unidade do usuário não se liga a nenhuma DRE.
USUARIOS = """
select
    count(*) filter (
        where ultimo_login >= now() - interval '30 days'
    ) as acessaram_30_dias,
    count(*) as cadastrados
from usuario
where not excluido
"""

# Conta em qualquer situação, inclusive rascunho. Na DRE, vale a regra do
# próprio sistema: a proposta conta se estiver ligada à DRE escolhida ou à
# opção "Todas" (``dre.todos``).
PROPOSTAS_POR_SITUACAO = """
select
    p.situacao,
    count(*) filter (
        where p.criado_em >= %(inicio)s::date and p.criado_em < %(fim)s::date
    ) as periodo,
    count(*) filter (
        where p.criado_em >= %(anterior)s::date
            and p.criado_em < %(inicio)s::date
    ) as periodo_anterior,
    count(*) as historico
from proposta p
where not p.excluido
    and (
        %(dre)s::text is null
        or exists (
            select 1
            from proposta_dre pd
            join dre d on d.id = pd.dre_id
            where pd.proposta_id = p.id
                and not pd.excluido
                and (d.todos or d.dre_id = %(dre)s::text)
        )
    )
group by p.situacao
"""

# A DRE da inscrição é a da lotação do inscrito no momento da inscrição: a
# do cargo ou, se ela estiver vazia, a da função.
INSCRICOES_POR_SITUACAO = """
select
    i.situacao,
    count(*) filter (
        where i.criado_em >= %(inicio)s::date and i.criado_em < %(fim)s::date
    ) as periodo,
    count(*) filter (
        where i.criado_em >= %(anterior)s::date
            and i.criado_em < %(inicio)s::date
    ) as periodo_anterior,
    count(*) as historico
from inscricao i
where not i.excluido
    and (
        %(dre)s::text is null
        or coalesce(nullif(i.cargo_dre_codigo, ''), i.funcao_dre_codigo)
            = %(dre)s::text
    )
group by i.situacao
"""

# DREs oferecidas no filtro da tela, sem a opção "Todas".
DRES = """
select dre_id as codigo, abreviacao, nome
from dre
where not excluido
    and not coalesce(todos, false)
    and coalesce(dre_id, '') <> ''
order by ordem nulls last, abreviacao
"""
