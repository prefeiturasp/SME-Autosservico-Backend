"""Configuração do app limpeza."""

from django.apps import AppConfig


class LimpezaConfig(AppConfig):
    """Gateway de leitura do banco do Limpeza para métricas."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.limpeza"
    verbose_name = "Limpeza"
