"""Valida contratos externos para o fluxo de autenticação."""

from datetime import date

import pytest
from django.urls import reverse
from drf_spectacular.generators import SchemaGenerator

from apps.professores.models import ContratoExterno, Pessoa


def _url(cpf="01234567890") -> str:
    """Monta o caminho de consulta de contratos externos.

    Args:
        cpf: CPF utilizado no caminho da consulta.

    Returns:
        Caminho resolvido da rota de contratos externos.
    """
    return reverse(
        "funcionarios-contratos-externos-ativos", kwargs={"cpf": cpf}
    )


def _filtros(funcoes=None) -> dict:
    """Monta os parâmetros de funções externas para os testes.

    Args:
        funcoes: Códigos consultados; quando omitidos, usa a função 1.

    Returns:
        Parâmetros de consulta com a chave ``cd_funcao_externa``.
    """
    return {"cd_funcao_externa": [1] if funcoes is None else funcoes}


@pytest.mark.django_db
class TestContratosExternos:
    """Consulta contratos persistidos sem depender da projeção de UE."""

    @pytest.mark.parametrize(
        "funcao,funcoes_esperadas",
        [
            ([1], [1, 1]),
            ([48], [48]),
            ([7], [7]),
            ([9], []),
            ([49], [49]),
            ([51], [51]),
            ([1, 48], [1, 1, 48]),
            ([1, 7, 49, 51], [1, 1, 7, 49, 51]),
            ([1, 1, 7], [1, 1, 7]),
            ([9, 48], [48]),
        ],
    )
    def test_filtros_e_contrato_de_resposta(
        self, client, django_assert_num_queries, funcao, funcoes_esperadas
    ):
        """Filtra CPF, função e desligamento sem filtrar cancelamento."""
        pessoa = Pessoa.objects.create(
            codigo_pessoa=10, cpf="01234567890", nome="Nome civil"
        )
        outra = Pessoa.objects.create(
            codigo_pessoa=11, cpf="99999999999", nome="Outra pessoa"
        )
        dados = [
            (1, pessoa, 9, 1, None, None),
            (2, pessoa, 35, 1, None, date(2020, 1, 1)),
            (3, pessoa, 65, 48, None, None),
            (4, pessoa, 9, 1, 2, None),
            (5, pessoa, 999, None, None, None),
            (6, pessoa, 1, 7, None, None),
            (7, outra, 9, 1, None, None),
            (8, pessoa, 200, 49, None, None),
            (9, pessoa, 201, 51, None, None),
        ]
        for (
            codigo,
            titular,
            tipo,
            funcao_externa,
            motivo,
            cancelamento,
        ) in dados:
            ContratoExterno.objects.create(
                codigo_contrato=codigo,
                pessoa=titular,
                codigo_tipo_funcao=tipo,
                codigo_funcao_externo=funcao_externa,
                dc_funcao_externo=f"Função {funcao_externa}",
                dc_tipo_funcionario_externo="CONTRATADO",
                codigo_unidade_educacao="000532",
                codigo_tipo_ue=1,
                codigo_tipo_escola=4,
                codigo_motivo_desligamento=motivo,
                dt_cancelamento=cancelamento,
            )
        with django_assert_num_queries(1):
            resposta = client.get(_url(), _filtros(funcao))
        assert resposta.status_code == 200
        esperado = {
            "pessoa_id": 10,
            "cpf": "01234567890",
            "nome": "Nome civil",
            "ue_codigo": "000532",
        }
        assert resposta.json() == [
            {
                **esperado,
                "funcao": funcao,
                "dc_funcao_externo": f"Função {funcao}",
                "dc_tipo_funcionario_externo": "CONTRATADO",
                "tipo_ue": 1,
                "tipo_escola": 4,
            }
            for funcao in funcoes_esperadas
        ]

    def test_descricoes_ausentes(self, client, contrato_externo):
        """Retorna descrições nulas quando não estiverem cadastradas."""
        contrato_externo.codigo_funcao_externo = 1
        contrato_externo.save()
        resposta = client.get(_url(contrato_externo.pessoa.cpf), _filtros())
        assert resposta.status_code == 200
        assert len(resposta.json()) == 1
        contrato = resposta.json()[0]
        assert contrato["dc_funcao_externo"] is None
        assert contrato["dc_tipo_funcionario_externo"] is None

    @pytest.mark.parametrize(
        "funcao",
        [None, [], "", "abc", ["1.5"], [0], [-1], [1, "abc"], [1, -1]],
    )
    def test_funcao_obrigatoria_e_inteira_positiva(
        self, client, funcao, django_assert_num_queries
    ):
        """Recusa função ausente ou inválida sem consultar contratos."""
        filtros = {} if funcao is None else _filtros(funcao)
        with django_assert_num_queries(0):
            resposta = client.get(_url(), filtros)
        assert resposta.status_code == 400
        assert "cd_funcao_externa" in resposta.json()

    @pytest.mark.parametrize("outros_contratos", [0, 1, 2])
    def test_cancelamento_por_pessoa(
        self, client, contrato_externo, outros_contratos
    ):
        """Aceita outra função e unidade sem duplicar o contrato consultado."""
        contrato = contrato_externo
        contrato.codigo_funcao_externo = 1
        contrato.dt_cancelamento = date(2020, 1, 1)
        contrato.save()
        cpf = contrato.pessoa.cpf
        for codigo in range(outros_contratos):
            ContratoExterno.objects.create(
                codigo_contrato=20 + codigo,
                pessoa=contrato.pessoa,
                codigo_tipo_funcao=7,
                codigo_funcao_externo=2,
                codigo_unidade_educacao="999999",
            )
        ativos = client.get(_url(cpf), _filtros())
        assert ativos.status_code == 200
        assert len(ativos.json()) == int(bool(outros_contratos))
        externo = client.get(
            f"/api/v1/professores/funcionarios/funcionario-externo/{cpf}/"
        )
        if outros_contratos:
            assert externo.status_code == 200
            assert len(externo.json()) == outros_contratos + 1
        else:
            assert externo.status_code == 204
        resumo = client.get("/api/v1/funcionarios/resumo/", {"cpf": cpf})
        assert 1 in {linha["Cargo"] for linha in resumo.json()}

    def test_sem_contratos(self, client):
        """Retorna lista vazia quando o CPF não possui contratos elegíveis."""
        resposta = client.get(_url(), _filtros())
        assert resposta.status_code == 200
        assert resposta.json() == []

    def test_contrato_sem_pessoa(self, client):
        """Ignora contratos cujo vínculo com pessoa não foi carregado."""
        ContratoExterno.objects.create(
            codigo_contrato=1,
            pessoa_id=999,
            codigo_tipo_funcao=9,
            codigo_funcao_externo=1,
            codigo_unidade_educacao="000532",
        )
        assert client.get(_url(), _filtros()).json() == []

    @pytest.mark.parametrize(
        "cpf", ["123", "123456789012", "abcdefghijk", "012.345.678-90"]
    )
    def test_cpf_invalido(self, client, cpf, django_assert_num_queries):
        """Recusa CPF fora do formato antes de consultar o banco."""
        with django_assert_num_queries(0):
            resposta = client.get(_url(cpf), _filtros())
        assert resposta.status_code == 400
        assert "cpf" in resposta.json()

    def test_exige_autenticacao(self, anon, settings):
        """Mantém a autenticação por API key do microsserviço."""
        settings.API_KEY = "test-key"
        assert anon.get(_url(), _filtros()).status_code == 403

    @pytest.mark.parametrize("quantidade,status", [(1000, 200), (1001, 400)])
    def test_limite_de_funcoes(self, client, quantidade, status):
        """Aceita listas até o limite documentado."""
        resposta = client.get(
            _url(),
            _filtros(list(range(1, quantidade + 1))),
        )
        assert resposta.status_code == status

    def test_post_nao_permitido(self, client):
        """A consulta recebe os filtros no caminho e na query do GET."""
        assert client.post(_url(), {}, format="json").status_code == 405


def test_schema_contratos_externos():
    """Documenta o CPF no caminho e a lista de funções na query."""
    schema = SchemaGenerator().get_schema(request=None, public=True)
    operacao = schema["paths"][
        "/api/v1/funcionarios/{cpf}/contratos-externos-ativos/"
    ]["get"]
    assert operacao["tags"] == ["Funcionarios"]
    assert "requestBody" not in operacao
    cpf = next(p for p in operacao["parameters"] if p["name"] == "cpf")
    assert cpf["in"] == "path"
    funcoes = next(
        p for p in operacao["parameters"] if p["name"] == "cd_funcao_externa"
    )
    assert funcoes["in"] == "query"
    assert funcoes["required"] is True
    assert funcoes["style"] == "form"
    assert funcoes["explode"] is True
    assert funcoes["schema"]["type"] == "array"
    assert funcoes["schema"]["items"]["type"] == "integer"
    assert funcoes["schema"]["maxItems"] == 1000
    resposta = operacao["responses"]["200"]["content"]["application/json"]
    assert resposta["schema"]["type"] == "array"
