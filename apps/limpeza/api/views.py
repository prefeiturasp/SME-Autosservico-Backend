"""Views do app limpeza."""

from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.limpeza import service
from apps.limpeza.api.serializers import MetricasLimpezaSerializer


class MetricasLimpezaView(APIView):
    """Métricas do Limpeza, lidas do banco do sistema."""

    serializer_class = MetricasLimpezaSerializer

    @extend_schema(
        tags=["limpeza"],
        summary="Métricas do Limpeza",
        operation_id="limpeza_metricas",
        responses=MetricasLimpezaSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do Limpeza."""
        serializer = self.serializer_class(data=service.obter_metricas())
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
