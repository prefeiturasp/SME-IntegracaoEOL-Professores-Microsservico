"""Composição de linhas do cadastro atual e histórico."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from itertools import product
from typing import NamedTuple

from django.utils import timezone

from apps.professores.models import (
    ServidorVinculo,
)
from apps.professores.services.vinculos import (
    _FUNCAO,
    _Nomeacao,
)


@dataclass(frozen=True, kw_only=True)
class _CadastroServidor:
    """Combinação de vínculos e aula usada na resposta por servidor."""

    codigo_servidor: int
    codigo_rf: str | None
    nome: str
    cpf: str | None
    tipo_laudo: str | None
    cargo_base_id: int
    cargo_base: int | None
    codigo_cargo_sobreposto_referencia: int | None
    codigo_componente_curricular: int | None
    data_atribuicao: datetime | None
    tipo_escola_cargo_base: int | None
    tipo_unidade_educacao_base: int | None
    cargo_sobreposto_id: int | None
    codigo_cargo_sobreposto: int | None
    tipo_escola_cargo_sobreposto: int | None
    tipo_unidade_educacao_sobre: int | None
    codigo_funcao_atividade: int | None
    tipo_escola_funcao_atividade: int | None
    tipo_unidade_educacao_funcao_atividade: int | None


def _encerrados(
    linhas: list[ServidorVinculo], agora: datetime
) -> list[ServidorVinculo]:
    """Seleciona lotações e funções encerradas a partir de 2014.

    Args:
        linhas: Lotações ou funções de uma nomeação.
        agora: Limite superior exclusivo.

    Returns:
        Vínculos encerrados no período da consulta.
    """
    inicio = agora.replace(
        year=2014, month=1, day=1, hour=0, minute=0, second=0, microsecond=0
    )
    return [
        v
        for v in linhas
        if v.fim is not None
        and inicio <= v.fim < agora
        and (
            v.origem != _FUNCAO
            or (v.cancelamento is not None and v.cancelamento < agora)
        )
    ]


class _Atividade(NamedTuple):
    """Dados de função que dependem da unidade resolvida no EOL."""

    codigo: int | None
    escola: int | None
    unidade: int | None
    data: datetime | None


class _Aula(NamedTuple):
    """Campos da aula que distinguem as projeções do cadastro."""

    componente: int | None
    data: datetime | None
    escola: int | None


def _funcao_vigente(funcao: ServidorVinculo, agora: datetime) -> bool:
    """Verifica a vigência da função na data da consulta.

    Args:
        funcao: Vínculo de função atividade.
        agora: Instante de referência.

    Returns:
        Indica se a função integra o cadastro atual.
    """
    if funcao.fim is None:
        return funcao.cancelamento is None
    return funcao.fim > agora


def _atividades_atuais(
    item: _Nomeacao, agora: datetime
) -> Iterator[_Atividade]:
    """Resolve a unidade direta e a referência de tipo 3 da função.

    Args:
        item: Nomeação com suas funções.
        agora: Instante de referência.

    Yields:
        Funções com a unidade, a escola e a data de designação.
    """
    for funcao in item.origens[_FUNCAO]:
        if not _funcao_vigente(funcao, agora):
            continue
        tipos = []
        if funcao.unidade_valida and funcao.tipo_unidade != 3:
            tipos.append(funcao.tipo_unidade)
        if funcao.tem_referencia_tipo_3:
            tipos.append(3)
        for tipo in tipos or [None]:
            escola = funcao.tipo_escola
            yield _Atividade(
                funcao.codigo_funcao,
                escola if escola is not None else tipo,
                tipo,
                funcao.inicio,
            )


def _aulas_cadastro(
    item: _Nomeacao, agora: datetime, historico: bool
) -> set[_Aula]:
    """Seleciona aulas distintas conforme o recorte do cadastro.

    Args:
        item: Nomeação e aulas.
        agora: Referência do ano letivo.
        historico: Seleciona as aulas do cadastro histórico.

    Returns:
        Aulas elegíveis ou uma combinação vazia para preservar o cargo.
    """
    aulas = set()
    for aula in item.aulas:
        data = aula.data_atribuicao_origem
        if historico:
            if data is not None and timezone.localtime(data).year >= 2014:
                aulas.add(_Aula(aula.codigo_componente_curricular, data, None))
        elif aula.ano_atribuicao == agora.year and not aula.dt_cancelamento:
            aulas.add(
                _Aula(
                    aula.codigo_componente_curricular,
                    data,
                    aula.tipo_escola_atribuicao,
                )
            )
    return aulas or {_Aula(None, None, None)}


def _lotacoes_cadastro(
    item: _Nomeacao, agora: datetime, historico: bool
) -> list[ServidorVinculo]:
    """Seleciona as lotações da nomeação para o período consultado.

    Args:
        item: Nomeação com suas lotações.
        agora: Instante de referência.
        historico: Seleciona lotações encerradas.

    Returns:
        Lotações aplicáveis ao cadastro.
    """
    lotacoes = item.origens["lotacao"]
    if historico:
        return _encerrados(lotacoes, agora)
    return [
        v
        for v in lotacoes
        if v.cancelamento is None
        and (v.fim is None or timezone.localtime(v.fim).date() >= agora.date())
    ]


def _tipo_laudo_atual(item: _Nomeacao) -> str | None:
    """Obtém o tipo do último laudo sem cessação.

    Args:
        item: Nomeação com seus laudos.

    Returns:
        Tipo do laudo ou None quando não há laudo vigente.
    """
    laudo = max(
        (v for v in item.origens["laudo"] if v.fim is None),
        key=lambda v: v.codigo_laudo or 0,
        default=None,
    )
    return laudo.tipo_laudo if laudo else None


def _montar_cadastro(
    base: ServidorVinculo,
    lotacao: ServidorVinculo | None,
    atividade: _Atividade,
    sobreposto: ServidorVinculo | None,
    aula: _Aula,
    tipo_laudo: str | None,
    historico: bool,
) -> _CadastroServidor:
    """Monta uma linha do cadastro a partir dos vínculos da nomeação.

    Args:
        base: Cargo base da nomeação.
        lotacao: Lotação selecionada, se houver.
        atividade: Função e unidade de exercício.
        sobreposto: Cargo sobreposto, se houver.
        aula: Dados da atribuição.
        tipo_laudo: Tipo do laudo selecionado.
        historico: Indica o cadastro de turmas anteriores.

    Returns:
        Dados do servidor e dos vínculos selecionados.
    """
    escola = aula.escola
    data_lotacao = unidade = None
    if lotacao:
        data_lotacao = lotacao.fim if historico else lotacao.inicio
        unidade = lotacao.tipo_unidade
        if escola is None:
            escola = lotacao.tipo_escola

    id_sobreposto = cargo_sobreposto = None
    escola_sobreposto = unidade_sobreposto = None
    if sobreposto:
        id_sobreposto = sobreposto.cargo_sobreposto_id
        cargo_sobreposto = sobreposto.codigo_cargo
        unidade_sobreposto = sobreposto.tipo_unidade
        if sobreposto.unidade_valida:
            escola_sobreposto = sobreposto.tipo_escola

    return _CadastroServidor(
        codigo_servidor=base.codigo_servidor,
        codigo_rf=base.codigo_rf,
        nome=base.nome,
        cpf=None if historico else base.cpf,
        tipo_laudo=tipo_laudo,
        cargo_base_id=base.cargo_base_id,
        cargo_base=base.codigo_cargo,
        codigo_cargo_sobreposto_referencia=(
            None if historico else cargo_sobreposto
        ),
        codigo_componente_curricular=aula.componente,
        data_atribuicao=aula.data or data_lotacao or atividade.data,
        tipo_escola_cargo_base=escola,
        tipo_unidade_educacao_base=unidade,
        cargo_sobreposto_id=id_sobreposto,
        codigo_cargo_sobreposto=cargo_sobreposto,
        tipo_escola_cargo_sobreposto=escola_sobreposto,
        tipo_unidade_educacao_sobre=unidade_sobreposto,
        codigo_funcao_atividade=atividade.codigo,
        tipo_escola_funcao_atividade=atividade.escola,
        tipo_unidade_educacao_funcao_atividade=atividade.unidade,
    )


def _projecoes_cadastro(
    item: _Nomeacao, agora: datetime, *, historico: bool
) -> Iterator[_CadastroServidor]:
    """Combina lotações, funções, sobrepostos e aulas da mesma nomeação.

    Args:
        item: Nomeação e vínculos.
        agora: Instante de referência da consulta.
        historico: Usa os critérios de turmas anteriores.

    Yields:
        Combinações distintas dos campos de retorno, mesmo sem aula.
    """
    base = item.base
    if not historico and (
        base.fim is not None or base.cancelamento is not None
    ):
        return

    lotacoes = _lotacoes_cadastro(item, agora, historico)
    if historico:
        atividades = [
            _Atividade(f.codigo_funcao, f.tipo_escola, f.tipo_unidade, f.fim)
            for f in _encerrados(item.origens[_FUNCAO], agora)
        ]
        tipo_laudo = None
    else:
        atividades = list(_atividades_atuais(item, agora))
        tipo_laudo = _tipo_laudo_atual(item)

    sobrepostos = list(item.sobrepostos(agora))
    vistos = set()
    for lot, func, sobre, aula in product(
        lotacoes or [None],
        atividades or [_Atividade(None, None, None, None)],
        sobrepostos or [None],
        _aulas_cadastro(item, agora, historico),
    ):
        registro = _montar_cadastro(
            base, lot, func, sobre, aula, tipo_laudo, historico
        )
        if registro not in vistos:
            vistos.add(registro)
            yield registro
