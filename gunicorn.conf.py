"""Configuração do gunicorn, lida automaticamente da raiz do projeto.

O ``timeout`` fica acima do pior caso das métricas (cada consulta é
cancelada em 20s pelo PostgreSQL, ver ``apps/core/postgres_leitura.py``) e
logo acima do timeout HTTP do BFF (85s), para a desistência acontecer do
lado de lá. O log de acesso mostra cada requisição que chegou, com status
e duração.
"""

bind = "0.0.0.0:8000"
timeout = 90
accesslog = "-"
access_log_format = '%(h)s "%(r)s" %(s)s %(b)s %(M)sms'
