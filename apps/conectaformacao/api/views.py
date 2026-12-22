"""Views do app conectaformacao."""

from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.conectaformacao import service
from apps.conectaformacao.api.serializers import (
    ConectaFormacaoFiltrosQuerySerializer,
)
from apps.conectaformacao.api.serializers import (
    MetricasConectaFormacaoSerializer,
)


class MetricasConectaFormacaoView(APIView):
    """Métricas do Conecta Formação, lidas do banco do sistema."""

    serializer_class = MetricasConectaFormacaoSerializer

    @extend_schema(
        tags=["conectaformacao"],
        summary="Métricas do Conecta Formação",
        operation_id="conectaformacao_metricas",
        parameters=[ConectaFormacaoFiltrosQuerySerializer],
        responses=MetricasConectaFormacaoSerializer,
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Retorna o contrato de métricas do Conecta Formação."""
        params = ConectaFormacaoFiltrosQuerySerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)
        filtros = params.validated_data
        contrato = service.obter_metricas(
            data_inicio=filtros.get("data_inicio"),
            data_fim=filtros.get("data_fim"),
            dre=filtros.get("dre"),
        )
        serializer = self.serializer_class(data=contrato)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)
