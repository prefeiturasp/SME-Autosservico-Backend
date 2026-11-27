"""Configuração do app sigla."""

from django.apps import AppConfig


class SiglaConfig(AppConfig):
    """Gateway de leitura do banco do SIGLA para métricas."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.sigla"
    verbose_name = "SIGLA"
