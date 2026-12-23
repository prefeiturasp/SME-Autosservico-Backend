"""Configuração do app conectaformacao."""

from django.apps import AppConfig


class ConectaFormacaoConfig(AppConfig):
    """Gateway de leitura do banco do Conecta Formação para métricas."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.conectaformacao"
    verbose_name = "Conecta Formação"
