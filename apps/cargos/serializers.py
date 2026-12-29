"""Serializers do domínio de cargos."""

from rest_framework import serializers


class CargoSerializer(serializers.Serializer):
    """Serializa cargo no contrato legado."""

    codigo_cargo = serializers.IntegerField()  # noqa: N815
    nome_cargo = serializers.CharField()  # noqa: N815


class TipoConcursoSerializer(serializers.Serializer):
    """Serializa o tipo de concurso e seus cargos."""

    codigo = serializers.CharField()
    descricao = serializers.CharField(allow_blank=True)
    numero_processo = serializers.CharField()
    cargos = serializers.ListField(child=serializers.IntegerField())
