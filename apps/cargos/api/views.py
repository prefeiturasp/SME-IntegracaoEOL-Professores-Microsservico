"""Views do domínio de cargos."""

from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cargos import services
from apps.cargos.serializers import CargoSerializer, TipoConcursoSerializer

_TAG_CARGOS = ["Cargos"]


class CargosView(APIView):
    """Lista cargos ativos cadastrados no EOL."""

    @extend_schema(
        tags=_TAG_CARGOS,
        summary="Listar cargos",
        description="Lista cargos ativos cadastrados no EOL.",
        responses={200: CargoSerializer(many=True)},
    )
    def get(self, _request: object) -> Response:
        """Lista cargos ativos cadastrados no EOL.

        Args:
            _request: Requisição HTTP recebida pela API.

        Returns:
            Cargos ativos cadastrados no EOL.
        """
        cargos = services.listar_cargos()
        return Response(CargoSerializer(cargos, many=True).data)


class TiposConcursoView(APIView):
    """Lista tipos de concurso com seus códigos de cargo."""

    @extend_schema(
        tags=_TAG_CARGOS,
        summary="Listar tipos de concurso",
        description="Lista tipos de concurso e seus códigos de cargo.",
        responses={200: TipoConcursoSerializer(many=True)},
    )
    def get(self, _request: object) -> Response:
        """Lista tipos de concurso com seus códigos de cargo.

        Args:
            _request: Requisição HTTP recebida pela API.

        Returns:
            Tipos de concurso ou uma lista vazia quando não há registros.
        """
        tipos = services.listar_tipos_concurso()
        return Response(TipoConcursoSerializer(tipos, many=True).data)
