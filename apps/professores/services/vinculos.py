"""Nomeações, origens funcionais e atribuições do servidor."""

from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime

from apps.professores import repositories
from apps.professores.models import (
    AtribuicaoAula,
    ServidorVinculo,
)

_SOBREPOSTO = "cargo_sobreposto"


_FUNCAO = "funcao_atividade"


@dataclass
class _Nomeacao:
    """Agrupa as origens sem confundir nomeações de um mesmo RF."""

    base: ServidorVinculo
    origens: dict[str, list[ServidorVinculo]] = field(
        default_factory=lambda: defaultdict(list)
    )
    aulas: list[AtribuicaoAula] = field(default_factory=list)

    def sobrepostos(self, agora: datetime) -> Iterator[ServidorVinculo]:
        """Seleciona sobrepostos vigentes no instante da consulta.

        Args:
            agora: Instante de referência.

        Yields:
            Sobrepostos sem término ou com término futuro.
        """
        for item in self.origens[_SOBREPOSTO]:
            if item.fim is None or item.fim > agora:
                yield item

    def laudos(self, agora: datetime, historico: bool) -> set[str | None]:
        """Seleciona os tipos de laudo para o resumo por RF.

        Args:
            agora: Instante para verificar a cessação.
            historico: Aplica o filtro de turmas anteriores.

        Returns:
            Tipos distintos, incluindo nulo apenas se a origem permitir.
        """
        laudos = self.origens["laudo"]
        if not laudos:
            return {None}
        return {
            item.tipo_laudo
            for item in laudos
            if not historico
            or item.inicio is None
            or (
                item.tipo_laudo == "R"
                and (item.fim is None or item.fim >= agora)
            )
        }


def _nomeacoes(
    *,
    codigo_servidor: int | None = None,
    codigo_rf: str | None = None,
    cpf: str | None = None,
) -> list[_Nomeacao]:
    """Agrupa os vínculos e as aulas por cargo base.

    Args:
        codigo_servidor: Código do servidor no EOL.
        codigo_rf: Registro funcional do servidor.
        cpf: CPF do servidor.

    Returns:
        Nomeações com suas origens e aulas, inclusive as sem atribuição.
    """
    linhas = repositories.buscar_vinculos_servidor(
        codigo_servidor=codigo_servidor, codigo_rf=codigo_rf, cpf=cpf
    )
    bases = {
        linha.cargo_base_id: _Nomeacao(linha)
        for linha in linhas
        if linha.origem == "cargo_base"
    }
    for linha in linhas:
        if linha.origem != "cargo_base" and linha.cargo_base_id in bases:
            bases[linha.cargo_base_id].origens[linha.origem].append(linha)
    aulas = repositories.buscar_atribuicoes_por_nomeacoes(bases.keys())
    for aula in aulas:
        bases[aula.cargo_base_id].aulas.append(aula)
    return list(bases.values())
