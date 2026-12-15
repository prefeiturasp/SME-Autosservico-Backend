"""Views do app sigla."""

from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.sigla import service
from apps.sigla.api.serializers import MetricasSiglaSerializer


class MetricasSiglaView(APIView):
    """Métricas do SIGLA, via leitura direta do banco."""

    serializer_class = MetricasSiglaSerializer

    @extend_schema(
        tags=["sigla"],
        summary="Métricas do SIGLA",
        operation_id="sigla_metricas",
        responses=MetricasSiglaSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do SIGLA."""
        serializer = self.serializer_class(data=service.obter_metricas())
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
