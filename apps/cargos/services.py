"""Serviços do domínio de cargos."""

from itertools import groupby
from operator import attrgetter

from django.db.models import QuerySet

from apps.cargos import repositories
from apps.cargos.models import Cargo


def listar_cargos() -> QuerySet[Cargo]:
    """Lista cargos ativos cadastrados no EOL."""
    return repositories.listar_cargos()


def listar_tipos_concurso() -> list[dict[str, str | list[int]]]:
    """Agrupa os cargos por tipo de concurso e número de processo."""
    vinculos = repositories.listar_cargos_concurso()
    return [
        {
            "codigo": str(codigo),
            "descricao": descricao or "",
            "numero_processo": str(numero_processo),
            "cargos": sorted({vinculo.cargo for vinculo in grupo}),
        }
        for (codigo, numero_processo, descricao), grupo in groupby(
            vinculos, key=attrgetter("codigo", "numero_processo", "descricao")
        )
    ]
