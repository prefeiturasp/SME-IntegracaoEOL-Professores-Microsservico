"""Resumo cadastral, cargos e atividades por RF."""

from collections import defaultdict
from collections.abc import Iterator
from datetime import datetime
from itertools import product
from typing import Any, NamedTuple

from django.utils import timezone

from apps.professores.models import (
    AtribuicaoAula,
    ServidorVinculo,
)
from apps.professores.services.vinculos import (
    _FUNCAO,
    _SOBREPOSTO,
    _Nomeacao,
    _nomeacoes,
)

_ESCOLAS = (1, 3, 4, 16, 2, 17, 20, 28, 31)


_CARGOS_HISTORICOS = (
    3239,
    3247,
    3255,
    3263,
    3271,
    3280,
    3298,
    3301,
    3336,
    3344,
    3840,
    3859,
    3867,
    3874,
    3883,
    3884,
)


class _Cargo(NamedTuple):
    """Dados de uma origem elegível para o resumo ou a lista de cargos."""

    codigo: int
    escola: int | None
    unidade: int | None
    sobreposto: bool = False
    funcao: int | None = None
    componente: int | None = None


def _origens(
    nomeacao: _Nomeacao, agora: datetime, historico: bool
) -> Iterator[ServidorVinculo]:
    """Aplica os períodos de lotação e função usados nas consultas por RF.

    Args:
        nomeacao: Vínculos do cargo base.
        agora: Instante da consulta.
        historico: Seleciona os anos anteriores para a lista de cargos.

    Yields:
        Lotações, sobrepostos e funções elegíveis.
    """
    lotacoes = nomeacao.origens["lotacao"]
    if historico:
        elegiveis = [
            v
            for v in lotacoes
            if v.fim is not None
            and 2014 <= timezone.localtime(v.fim).year < agora.year
        ]
    else:
        elegiveis = [v for v in lotacoes if v.fim is None]
        yield from (v for v in nomeacao.origens[_FUNCAO] if v.fim is None)
    yield from elegiveis
    if elegiveis or (not historico and not lotacoes):
        yield from nomeacao.sobrepostos(agora)


def _aula_elegivel(
    aula: AtribuicaoAula, ano: int, historico: bool, resumo: bool
) -> bool:
    """Distingue o ano da data da aula do ano letivo da atribuição.

    Args:
        aula: Atribuição da nomeação.
        ano: Ano corrente.
        historico: Consulta de cargos de anos anteriores.
        resumo: Consulta cadastral por RF.

    Returns:
        Se a aula participa da projeção solicitada.
    """
    if not aula.unidade_atribuicao_valida or aula.dt_cancelamento:
        return False
    data = aula.data_atribuicao_origem
    ano_aula = timezone.localtime(data).year if data else None
    if historico:
        return ano_aula is not None and 2014 <= ano_aula < ano
    referencia = ano_aula if resumo else aula.ano_atribuicao
    return referencia == ano and aula.dt_disponibilizacao_aulas_origem is None


def _cargos(
    nomeacao: _Nomeacao,
    agora: datetime,
    *,
    historico: bool = False,
    resumo: bool = False,
) -> Iterator[_Cargo]:
    """Combina as origens funcionais e as aulas para consultas por RF.

    Args:
        nomeacao: Cargo base e respectivas origens.
        agora: Instante da consulta.
        historico: Aplica o recorte de cargos de anos anteriores.
        resumo: Usa a data da aula na consulta cadastral.

    Yields:
        Dados de cargo e unidade de cada origem elegível.
    """
    for v in _origens(nomeacao, agora, historico):
        if v.cargo_valido and v.unidade_valida and v.codigo_cargo is not None:
            yield _Cargo(
                v.codigo_cargo,
                v.tipo_escola,
                v.tipo_unidade,
                v.origem == _SOBREPOSTO,
                v.codigo_funcao,
            )
    base = nomeacao.base
    if not base.cargo_valido or base.codigo_cargo is None:
        return
    if not historico and base.fim is not None:
        return
    for aula in nomeacao.aulas:
        if _aula_elegivel(aula, agora.year, historico, resumo):
            yield _Cargo(
                base.codigo_cargo,
                aula.tipo_escola_atribuicao,
                aula.tipo_unidade_atribuicao,
                componente=(
                    aula.codigo_componente_curricular
                    if aula.componente_ativo
                    else None
                ),
            )


def buscar_resumo_servidor(
    rf: str, *, historico: bool
) -> list[dict[str, Any]]:
    """Consulta a identificação e o enquadramento funcional por RF.

    Args:
        rf: Registro funcional, preservando zeros à esquerda.
        historico: Seleciona o recorte de laudos para turmas anteriores.

    Returns:
        Combinações distintas de cadastro, cargo, tipos de unidade e laudo.
    """
    agora = timezone.localtime()
    resultados = {}
    for item in _nomeacoes(codigo_rf=rf):
        base = item.base
        for cargo, laudo in product(
            _cargos(item, agora, resumo=True), item.laudos(agora, historico)
        ):
            dados = {
                "Rf": base.codigo_rf,
                "Nome": base.nome,
                "Cpf": base.cpf,
                "Cargo": cargo.codigo,
                "TipoEscola": cargo.escola,
                "TipoUnidadeEducacao": cargo.unidade,
                "TipoLaudo": laudo,
            }
            resultados[tuple(dados.values())] = dados
    return list(resultados.values())


def _cargo_elegivel(cargo: _Cargo, historico: bool) -> bool:
    """Verifica se o cargo pertence ao recorte da consulta de atividades.

    Args:
        cargo: Cargo da nomeação.
        historico: Indica se a consulta abrange anos anteriores.

    Returns:
        Indica se o cargo deve participar do agrupamento.
    """
    if historico:
        return cargo.codigo in _CARGOS_HISTORICOS
    return cargo.escola is None or cargo.escola in _ESCOLAS


def buscar_cargos_atividades(
    rf: str, *, historico: bool
) -> list[dict[str, Any]]:
    """Consulta os cargos e componentes usados para relacionar perfis.

    Args:
        rf: Registro funcional.
        historico: Seleciona o histórico de cargos e atividades.

    Returns:
        Cargos distintos por nomeação, função, sobreposto e componente.
    """
    agora = timezone.localtime()
    grupos: dict[tuple[int, int, bool, int | None], set[int | None]] = (
        defaultdict(set)
    )
    for item in _nomeacoes(codigo_rf=rf):
        for cargo in _cargos(item, agora, historico=historico):
            if not _cargo_elegivel(cargo, historico):
                continue
            chave = (
                item.base.cargo_base_id,
                cargo.codigo,
                cargo.sobreposto,
                cargo.funcao,
            )
            grupos[chave].add(cargo.componente)
    resultado = []
    for (base, codigo, sobre, funcao), componentes in grupos.items():
        if historico:
            componentes = {
                max((c for c in componentes if c is not None), default=None)
            }
        for componente in sorted(componentes, key=lambda c: c or 0):
            resultado.append(
                {
                    "CargoBase": base,
                    "CdCargo": codigo,
                    "CdTipoFuncao": funcao,
                    "Sobreposto": sobre,
                    "ComponenteCurricular": componente,
                }
            )
    return resultado
