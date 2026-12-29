"""Contratos de vínculos de servidores e consultas de turmas anteriores."""

from datetime import date, timedelta

import pytest
from django.utils import timezone

from apps.professores.models import (
    AtribuicaoAula,
    ServidorVinculo,
)

pytestmark = pytest.mark.django_db
_BASE = "/api/v1/professores/servidores/"
_RESUMO = _BASE + "resumo/"
_CARGOS = _BASE + "cargos-atividades/"
_USUARIO = _BASE + "buscar-usuario-eol/"
_HISTORICO = _USUARIO + "historico/"
_RF = {"codigo_rf": "0012345"}
_ANTERIOR = {**_RF, "historico": "true"}
_CODIGO = {"codigo_servidor": 123}


def _vinculo(origem, base=42, **campos):
    """Cria uma origem da nomeação no cadastro consolidado."""
    dados = {
        **_RF,
        **_CODIGO,
        "nome": "Ana",
        "cpf": "00123456789",
        "cargo_base_id": base,
        "codigo_cargo": 3239,
        "origem": origem,
        "cargo_valido": True,
        "unidade_valida": True,
        "tipo_escola": 1,
        "tipo_unidade": 10,
    }
    return ServidorVinculo.objects.create(**(dados | campos))


def _aula(base=42, **campos):
    """Cria uma aula sem exigir cargo na tabela unitária."""
    dados = {
        "cargo_base_id": base,
        "codigo_componente_curricular": 7,
        "ano_atribuicao": timezone.localdate().year,
        "data_atribuicao_origem": timezone.now(),
        "tipo_escola_atribuicao": 4,
        "tipo_unidade_atribuicao": 13,
        "unidade_atribuicao_valida": True,
        "componente_ativo": True,
    }
    return AtribuicaoAula.objects.create(**(dados | campos))


def test_origens_por_rf(client, django_assert_num_queries):
    """Preserva os tipos de cada origem e os critérios de ano e escola."""
    _vinculo("cargo_base")
    _vinculo("lotacao", tipo_escola=99)
    _vinculo(
        "cargo_sobreposto", codigo_cargo=3247, tipo_escola=3, tipo_unidade=11
    )
    _vinculo(
        "funcao_atividade", codigo_funcao=80, tipo_escola=17, tipo_unidade=12
    )
    _vinculo("lotacao", codigo_cargo=99, unidade_valida=False)
    _aula(ano_atribuicao=2015)
    with django_assert_num_queries(2):
        resumo = client.get(_RESUMO, _RF).json()
    assert {
        (r["Cargo"], r["TipoEscola"], r["TipoUnidadeEducacao"]) for r in resumo
    } == {
        (3239, 99, 10),
        (3247, 3, 11),
        (3239, 17, 12),
        (3239, 4, 13),
    }
    assert all(
        r["Rf"] == "0012345" and r["Cpf"] == "00123456789" for r in resumo
    )
    with django_assert_num_queries(2):
        cargos = client.get(_CARGOS, _RF).json()
    assert {
        (r["CdCargo"], r["CdTipoFuncao"], r["Sobreposto"]) for r in cargos
    } == {
        (3239, 80, False),
        (3247, None, True),
    }


def test_resumo_historico_filtra_laudo_por_nomeacao(client):
    """Não mistura laudos de nomeações diferentes no mesmo RF."""
    inicio = timezone.now() - timedelta(days=100)
    _vinculo("cargo_base")
    _vinculo("lotacao")
    _vinculo("laudo", tipo_laudo="D", inicio=inicio)
    _vinculo("laudo", tipo_laudo="R", inicio=inicio, fim=inicio)
    assert {r["TipoLaudo"] for r in client.get(_RESUMO, _RF).json()} == {
        "D",
        "R",
    }
    assert client.get(_RESUMO, _ANTERIOR).json() == []
    _vinculo("laudo", tipo_laudo="R", inicio=inicio)
    _vinculo("cargo_base", 43)
    _aula(43)
    assert {r["TipoLaudo"] for r in client.get(_RESUMO, _ANTERIOR).json()} == {
        "R",
        None,
    }


def test_historico_cargos_agrupa_por_nomeacao(client):
    """Seleciona o maior componente ativo por nomeação elegível."""
    fim = timezone.localtime().replace(year=2014, month=2, day=1)
    for base in [42, 43]:
        _vinculo("cargo_base", base)
        _vinculo("lotacao", base, fim=fim)
    _vinculo("lotacao", codigo_cargo=3310, fim=fim)
    _vinculo("cargo_sobreposto", codigo_cargo=3247)
    for ano, codigo, ativo, cancelado in [
        (2013, 14, True, False),
        (2014, 4, True, False),
        (2015, 7, True, False),
        (2016, 9, True, True),
        (2017, 12, False, False),
        (timezone.localdate().year, 21, True, False),
    ]:
        _aula(
            codigo_componente_curricular=codigo,
            data_atribuicao_origem=fim.replace(year=ano),
            componente_ativo=ativo,
            dt_cancelamento=fim.date() if cancelado else None,
        )
    linhas = client.get(_CARGOS, _ANTERIOR).json()
    assert [
        (r["CargoBase"], r["CdCargo"], r["ComponenteCurricular"])
        for r in linhas
    ] == [(42, 3239, 7), (42, 3247, None), (43, 3239, None)]
    assert all(not r["Sobreposto"] for r in client.get(_CARGOS, _RF).json())


def test_ano_letivo_e_disponibilizacao(client):
    """O resumo usa a data da aula e cargos atuais usam o ano letivo."""
    _vinculo("cargo_base")
    for codigo, ativo, disponivel in [
        (7, True, None),
        (8, False, None),
        (9, True, date.today()),
    ]:
        _aula(
            codigo_componente_curricular=codigo,
            componente_ativo=ativo,
            data_atribuicao_origem=timezone.now().replace(year=2015, day=1),
            dt_disponibilizacao_aulas_origem=disponivel,
        )
    assert client.get(_RESUMO, _RF).json() == []
    assert {
        r["ComponenteCurricular"] for r in client.get(_CARGOS, _RF).json()
    } == {7, None}


def test_historico_por_codigo(client, django_assert_num_queries):
    """Combina origens sem perder cargos sem aula nem alterar a rota atual."""
    fim = timezone.localtime().replace(year=2014, month=2, day=1)
    _vinculo("cargo_base", fim=fim)
    _vinculo("cargo_base", 43)
    _vinculo("lotacao", fim=fim)
    _vinculo("lotacao", fim=fim.replace(year=2013), tipo_escola=99)
    _vinculo("funcao_atividade", fim=fim, cancelamento=fim, codigo_funcao=12)
    _vinculo("funcao_atividade", fim=fim, codigo_funcao=99)
    for codigo in [54, 55]:
        _vinculo(
            "cargo_sobreposto", cargo_sobreposto_id=codigo, codigo_cargo=3247
        )
    for componente in [7, 7, 8]:
        _aula(
            data_atribuicao_origem=fim,
            dt_cancelamento=fim.date(),
            codigo_componente_curricular=componente,
        )
    with django_assert_num_queries(2):
        dados = client.get(_HISTORICO, _CODIGO).json()
    assert [r["Id"] for r in dados["Cargos"]] == [42, 42, 42, 42, 43]
    assert len(dados["CargosSobrePosto"]) == 4
    assert dados["Cargos"][0]["FuncaoAtividade"]["Codigo"] == 12
    assert dados["Cargos"][-1]["DataAtribuicao"] is None
    for filtro in [_RF, _CODIGO]:
        atual = client.get(_USUARIO, filtro).json()
        assert [r["Id"] for r in atual["Cargos"]] == [43]


def test_historico_sem_rf(client):
    """Trata o cadastro de nomeação sem RF como conflito."""
    _vinculo("cargo_base", codigo_rf=None)
    assert client.get(_HISTORICO, _CODIGO).status_code == 409


@pytest.mark.parametrize("url", [_RESUMO, _CARGOS, _HISTORICO])
def test_identificador_obrigatorio(client, url):
    """Rejeita consultas sem identificação."""
    assert client.get(url).status_code == 400


def test_sem_correspondencia(client):
    """Diferencia usuário ausente de listas vazias."""
    assert client.get(_HISTORICO, _CODIGO).status_code == 204
    assert client.get(_RESUMO, _RF).json() == []
    assert client.get(_CARGOS, _ANTERIOR).json() == []


@pytest.mark.parametrize("filtro", [_CODIGO, _RF, {"cpf": "00123456789"}])
def test_cadastro_por_vinculos(client, django_assert_num_queries, filtro):
    """Preserva unidade direta e referência na mesma função, mesmo sem aula."""
    _vinculo("cargo_base")
    _vinculo("cargo_base", base=43, cancelamento=timezone.now())
    _vinculo(
        "funcao_atividade",
        codigo_funcao=80,
        tipo_unidade=1,
        tipo_escola=4,
        tem_referencia_tipo_3=True,
    )
    with django_assert_num_queries(2):
        dados = client.get(_USUARIO, filtro).json()
    assert [r["Id"] for r in dados["Cargos"]] == [42, 42]
    funcoes = [r["FuncaoAtividade"] for r in dados["Cargos"]]
    assert [f["TipoUnidadeEducacao"] for f in funcoes] == [1, 3]
    assert all(f["Codigo"] == 80 and f["TipoEscola"] == 4 for f in funcoes)


def test_servidor_apenas_com_nomeacao_encerrada(client):
    """Preserva o cadastro histórico mesmo sem cargo atual ou atribuição."""
    fim = timezone.localtime().replace(
        year=timezone.localdate().year - 1, month=6, day=1
    )
    _vinculo("cargo_base", fim=fim)
    _vinculo("lotacao", fim=fim)
    assert client.get(_USUARIO, _CODIGO).status_code == 204
    historico = client.get(_HISTORICO, _CODIGO).json()
    assert [cargo["Id"] for cargo in historico["Cargos"]] == [42]
    for filtro in (_RF, _ANTERIOR):
        assert client.get(_RESUMO, filtro).json() == []
    assert client.get(_CARGOS, _RF).json() == []
    anteriores = client.get(_CARGOS, _ANTERIOR).json()
    assert [(r["CargoBase"], r["CdCargo"]) for r in anteriores] == [(42, 3239)]
