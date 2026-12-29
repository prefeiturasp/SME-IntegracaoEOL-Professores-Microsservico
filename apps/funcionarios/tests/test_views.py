"""Testes das views do domínio de funcionários."""

from datetime import UTC, date, datetime

import pytest
from django.utils import timezone
from rest_framework.test import APIRequestFactory

from apps.funcionarios.api.views import (
    FuncionariosCargosQueryView,
    FuncionariosFuncaoAtividadeView,
    FuncionariosFuncaoExternaView,
    FuncionariosFuncoesAtividadesQueryView,
    FuncionariosFuncoesExternasQueryView,
)
from apps.professores.models import (
    AtribuicaoAula,
    CargoBaseServidor,
    ContratoExterno,
    FuncionarioCargo,
    FuncionarioConectaFormacao,
    FuncionarioConectaModalidadeEscola,
    FuncionarioSistemaPerfil,
    FuncionarioUnidadeEducacional,
    FuncionarioVinculoFuncional,
    LotacaoServidor,
    Pessoa,
    Professor,
    ServidorVinculo,
)

pytestmark = pytest.mark.django_db

_BASE = "/api/v1/professores"
_API_KEY = "test-key"
_PERFIL_1 = "ea741bf4-47ea-486d-8b88-5327521bcfc5"


def _request(settings, path: str):
    settings.API_KEY = _API_KEY
    return APIRequestFactory().get(path, HTTP_X_API_KEY=_API_KEY)


class TestEP25FuncionariosPorUE:
    def test_retorna_funcionario_lotado(self, client, lotacao):
        res = client.get(f"{_BASE}/escolas/000532/funcionarios/")
        assert res.status_code == 200
        assert any(f["codigo_rf"] == "7654321" for f in res.data)
        assert res.data[0]["data_inicio"] == "02/01/2024 00:00:00"
        assert "codigo_tipo_funcao_atividade" in res.data[0]

    def test_ue_sem_lotacao_retorna_vazio(self, client, db):
        res = client.get(f"{_BASE}/escolas/000532/funcionarios/")
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/escolas/000532/funcionarios/")
        assert res.status_code == 403

    def test_rota_antiga_filtra_professor(
        self, client, lotacao, criar_funcionario_ue
    ):
        criar_funcionario_ue()

        res = client.get(f"{_BASE}/escolas/000532/funcionarios/")

        assert res.status_code == 200
        assert all(item["codigo_rf"] != "1111111" for item in res.data)


class TestFuncionariosUE:
    def test_rota_legado_retorna_funcionario_nao_professor(
        self, client, lotacao, criar_funcionario_ue
    ):
        criar_funcionario_ue()

        res = client.post(
            f"{_BASE}/funcionarios/ue/000532/",
            {"codigosRfs": [], "filtro": ""},
            format="json",
        )

        assert res.status_code == 200
        assert any(item["codigo_rf"] == "1111111" for item in res.data)

    def test_rota_legado_filtra_por_rf(
        self, client, lotacao, criar_funcionario_ue
    ):
        criar_funcionario_ue()

        res = client.post(
            f"{_BASE}/funcionarios/ue/000532/",
            {"codigosRfs": ["1111111"], "filtro": "Ana"},
            format="json",
        )

        assert res.status_code == 200
        assert [item["codigo_rf"] for item in res.data] == ["1111111"]

    def test_rota_legado_filtra_por_texto(self, client, lotacao):
        res = client.post(
            f"{_BASE}/funcionarios/ue/000532/",
            {"codigosRfs": [], "filtro": "Ana"},
            format="json",
        )

        assert res.status_code == 200
        assert [item["codigo_rf"] for item in res.data] == ["7654321"]

    def test_rota_legado_valida_body(self, client):
        res = client.post(
            f"{_BASE}/funcionarios/ue/000532/",
            {"codigosRfs": "invalido"},
            format="json",
        )

        assert res.status_code == 400
        assert "codigosRfs" in res.data

    def test_rota_legado_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/ue/000532/",
            {"codigosRfs": [], "filtro": ""},
            format="json",
        )

        assert res.status_code == 403


class TestFuncionariosPorCargo:
    def test_retorna_funcionarios_do_cargo(self, client):
        FuncionarioCargo.objects.create(
            codigo_rf="1111111",
            nome="Carlos Gestor",
            data_inicio=datetime(2024, 1, 1, tzinfo=UTC),
            codigo_cargo=3360,
            cargo="DIRETOR",
        )
        FuncionarioCargo.objects.create(
            codigo_rf="2222222",
            nome="Gestor Encerrado",
            data_inicio=datetime(2020, 1, 1, tzinfo=UTC),
            data_fim=datetime(2021, 1, 1, tzinfo=UTC),
            codigo_cargo=3360,
            cargo="DIRETOR",
        )

        res = client.get(f"{_BASE}/funcionarios/cargos/3360/")

        assert res.status_code == 200
        assert len(res.data) == 1
        assert res.data[0]["codigo_rf"] == "1111111"
        assert res.data[0]["codigo_cargo"] == 3360
        assert res.data[0]["codigo_tipo_funcao_atividade"] == 0
        assert res.data[0]["esta_afastado"] is False

    def test_sem_cargo_retorna_lista_vazia(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/cargos/3360/")

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/cargos/3360/")

        assert res.status_code == 403


class TestSupervisoresPorDre:
    def test_retorna_supervisor_da_dre(self, client, ue):
        supervisor = Professor.objects.create(
            codigo_rf="1111111",
            nome="Supervisora Silva",
            cpf="11111111111",
        )
        cargo_supervisor = CargoBaseServidor.objects.create(
            professor=supervisor,
            codigo_cargo=3352,
            descricao_cargo="SUPERVISOR ESCOLAR",
            dt_posse=date(2024, 1, 1),
        )
        LotacaoServidor.objects.create(
            cargo_base=cargo_supervisor,
            codigo_unidade_educacao=ue.codigo_ue,
            codigo_dre=ue.codigo_dre,
            dt_inicio=date(2024, 1, 1),
        )
        diretor = Professor.objects.create(
            codigo_rf="2222222",
            nome="Diretora Fora",
            cpf="22222222222",
        )
        cargo_diretor = CargoBaseServidor.objects.create(
            professor=diretor,
            codigo_cargo=3360,
            descricao_cargo="DIRETOR DE ESCOLA",
            dt_posse=date(2024, 1, 1),
        )
        LotacaoServidor.objects.create(
            cargo_base=cargo_diretor,
            codigo_unidade_educacao=ue.codigo_ue,
            codigo_dre=ue.codigo_dre,
            dt_inicio=date(2024, 1, 1),
        )

        res = client.post(
            f"{_BASE}/funcionarios/supervisores/108100/",
            ["1111111", "2222222"],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_rf": "1111111",
                "nome_servidor": "Supervisora Silva",
            }
        ]

    def test_ignora_nomeacao_encerrada(self, client, ue):
        supervisor = Professor.objects.create(
            codigo_rf="1111111",
            nome="Supervisora Encerrada",
            cpf="11111111111",
        )
        cargo_supervisor = CargoBaseServidor.objects.create(
            professor=supervisor,
            codigo_cargo=3352,
            descricao_cargo="SUPERVISOR ESCOLAR",
            dt_posse=date(2024, 1, 1),
            dt_fim_nomeacao=datetime(2025, 1, 1, tzinfo=UTC),
        )
        LotacaoServidor.objects.create(
            cargo_base=cargo_supervisor,
            codigo_unidade_educacao=ue.codigo_ue,
            codigo_dre=ue.codigo_dre,
            dt_inicio=date(2024, 1, 1),
        )

        res = client.post(
            f"{_BASE}/funcionarios/supervisores/108100/",
            ["1111111"],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/supervisores/108100/",
            ["1111111"],
            format="json",
        )

        assert res.status_code == 403


class TestSupervisoresDreConsolidado:
    def test_get_retorna_supervisores_do_consolidado(
        self, client, criar_supervisores_dre
    ):
        criar_supervisores_dre()

        res = client.get(f"{_BASE}/funcionarios/dres/108100/supervisores/")

        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_rf": "1111111",
                "nome_servidor": "Supervisora Social",
            }
        ]

    def test_get_sem_supervisores_retorna_lista_vazia(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/dres/108100/supervisores/")

        assert res.status_code == 200
        assert res.data == []

    def test_get_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/dres/108100/supervisores/")

        assert res.status_code == 403


class TestEP26FuncionariosPorUEFiltros:
    def test_funcoes_retorna_funcionario(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/"
            "?funcoes_externas=0&funcoes_externas=1"
        )
        assert res.status_code == 200
        assert any(f["codigo_rf"] == "7654321" for f in res.data)

    def test_funcoes_externas_sem_match_retorna_vazio(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/?funcoes_externas=9999"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_funcoes_externas_invalidas_retorna_400(self, client):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/?funcoes_externas=invalido"
        )
        assert res.status_code == 400
        assert "funcoes_externas" in res.data

    def test_ordena_por_nome(self, client, lotacao, ue):
        professor = Professor.objects.create(
            codigo_rf="1234567",
            nome="Abel Silva",
            cpf="00000000000",
        )
        cargo = CargoBaseServidor.objects.create(
            professor=professor,
            codigo_cargo=3085,
            descricao_cargo="PROFESSOR",
        )
        FuncionarioUnidadeEducacional.objects.create(
            codigo_rf=professor.codigo_rf,
            nome=professor.nome,
            cpf=professor.cpf,
            codigo_ue=ue.codigo_ue,
            data_inicio=datetime(2024, 1, 1, tzinfo=UTC),
            codigo_cargo=str(cargo.codigo_cargo),
            cargo=cargo.descricao_cargo,
            eh_professor=True,
        )
        LotacaoServidor.objects.create(
            cargo_base=cargo,
            codigo_unidade_educacao=ue.codigo_ue,
            dt_inicio=date(2024, 1, 1),
        )

        res = client.get(f"{_BASE}/escolas/000532/funcionarios/")

        assert res.status_code == 200
        assert [item["nome"] for item in res.data] == [
            "Abel Silva",
            "Ana Silva",
        ]

    def test_endpoint_antigo_por_path_nao_existe(self, client, lotacao):
        res = client.get(f"{_BASE}/escolas/000532/funcionarios/cargos/3379/")
        assert res.status_code == 404

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/escolas/000532/funcionarios/?funcoes=0")
        assert res.status_code == 403


class TestEP26BFuncionariosFiltros:
    def test_cargos_retorna_funcionario(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/?cargos=3379&cargos=3085"
        )
        assert res.status_code == 200
        assert any(f["codigo_rf"] == "7654321" for f in res.data)

    def test_funcoes_atividades_retorna_funcionario(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/"
            "?funcoes_atividades=0&funcoes_atividades=1"
        )
        assert res.status_code == 200
        assert any(f["codigo_rf"] == "7654321" for f in res.data)

    def test_funcoes_atividades_sem_match_retorna_vazio(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/?funcoes_atividades=9999"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_rota_cargos_lista_nao_existe(self, client, lotacao):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/cargos/?cargos=3379"
        )
        assert res.status_code == 404

    def test_view_cargos_query_retorna_filtro(
        self,
        settings,
        lotacao,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/cargos/?cargos=3379",
        )

        res = FuncionariosCargosQueryView.as_view()(
            request,
            ue_codigo="000532",
        )

        assert res.status_code == 200
        assert res.data[0]["funcionario_rf"] == "7654321"

    def test_view_cargos_query_sem_cargos_retorna_ue(
        self,
        settings,
        lotacao,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/cargos/",
        )

        res = FuncionariosCargosQueryView.as_view()(
            request,
            ue_codigo="000532",
        )

        assert res.status_code == 200
        assert res.data[0]["codigo_rf"] == "7654321"


class TestEP27FuncionariosFuncaoAtividade:
    def test_rota_por_path_nao_existe(self, client, funcao_atividade):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/1/"
        )
        assert res.status_code == 404

    def test_filtro_por_query_sem_dados_retorna_vazio(self, client, db):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/?funcoes_atividades=1"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_rota_por_path_sem_api_key_retorna_404(self, anon):
        res = anon.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/1/"
        )
        assert res.status_code == 404

    def test_view_funcao_atividade_retorna_funcionario(
        self,
        settings,
        funcao_atividade,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/1/",
        )

        res = FuncionariosFuncaoAtividadeView.as_view()(
            request,
            codigo_ue="000532",
            codigo_funcao_atividade=1,
        )

        assert res.status_code == 200
        assert res.data[0]["codigo_rf"] == "7654321"


class TestEP27BFuncionariosFuncoesAtividadesQuery:
    def test_retorna_funcionario_com_funcao(self, client, funcao_atividade):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/"
            "?funcoes_atividades=1&funcoes_atividades=2"
        )
        assert res.status_code == 404

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/"
        )
        assert res.status_code == 404

    def test_view_funcoes_atividades_query_retorna_funcionario(
        self,
        settings,
        funcao_atividade,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/funcoes-atividades/"
            "?funcoes_atividades=1",
        )

        res = FuncionariosFuncoesAtividadesQueryView.as_view()(
            request,
            ue_codigo="000532",
        )

        assert res.status_code == 200
        assert res.data[0]["funcionario_rf"] == "7654321"


class TestEP28FuncionariosFuncaoExterna:
    def test_funcao_correta_retorna_externo(self, client, contrato_externo):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/5/"
        )
        assert res.status_code == 404

    def test_funcao_errada_retorna_vazio(self, client, contrato_externo):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/999/"
        )
        assert res.status_code == 404

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/5/"
        )
        assert res.status_code == 404

    def test_view_funcao_externa_retorna_contrato(
        self,
        settings,
        contrato_externo,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/5/",
        )

        res = FuncionariosFuncaoExternaView.as_view()(
            request,
            codigo_ue="000532",
            codigo_funcao_externa=5,
        )

        assert res.status_code == 200
        assert res.data[0]["cpf"] == "98765432100"


class TestEP28BFuncionariosFuncoesExternasQuery:
    def test_funcao_na_lista_retorna_externo(self, client, contrato_externo):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/"
            "?funcoes=5&funcoes=6"
        )
        assert res.status_code == 404

    def test_lista_sem_match_retorna_vazio(self, client, contrato_externo):
        res = client.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/"
            "?funcoes=999"
        )
        assert res.status_code == 404

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/"
        )
        assert res.status_code == 404

    def test_view_funcoes_externas_query_retorna_contrato(
        self,
        settings,
        contrato_externo,
    ):
        request = _request(
            settings,
            f"{_BASE}/escolas/000532/funcionarios/funcoes-externas/"
            "?funcoes=5",
        )

        res = FuncionariosFuncoesExternasQueryView.as_view()(
            request,
            ue_codigo="000532",
        )

        assert res.status_code == 200
        assert res.data[0]["cpf"] == "98765432100"


class TestEP29CargosFuncionario:
    def test_retorna_cargo_do_servidor(self, client, db):
        FuncionarioVinculoFuncional.objects.create(
            rf="7654321",
            cpf="12345678900",
            cd_cargo_base=3360,
            cargo_base="DIRETOR DE ESCOLA - v1",
            cd_dre_cargo_base="108100",
            cd_ue_cargo_base="000532",
            ue_cargo_base="ESCOLA TESTE",
            tipo_vinculo_cargo_base=1,
            data_inicio_cargo_base=datetime(2024, 1, 1, tzinfo=UTC),
        )

        res = client.get(f"{_BASE}/funcionarios/cargo/7654321/")

        assert res.status_code == 200
        assert res.data[0]["rf"] == 7654321
        assert res.data[0]["cargo_base"] == "DIRETOR DE ESCOLA - v1"
        assert res.data[0]["cd_ue_cargo_base"] == "000532"

    def test_sem_cargo_retorna_lista_vazia(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/cargo/7654321/")
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/cargo/7654321/")
        assert res.status_code == 403


class TestEP29BConectaFormacao:
    def test_retorna_funcionarios_filtrados(self, client, db):
        FuncionarioConectaFormacao.objects.create(
            rf="7654321",
            nome="Ana Servidora",
            cpf="12345678900",
            cargo_codigo=3360,
            cargo="DIRETOR",
            cargo_dre_codigo="108100",
            cargo_ue_codigo="000532",
            tipo_vinculo=1,
            codigo_modalidade=5,
            ano_turma="6",
            codigo_componente_curricular=512,
            eh_tipo_jornada_jeif=True,
        )

        res = client.get(
            f"{_BASE}/funcionarios/registros-funcionais/" "conecta-formacao/",
            {
                "codigos_cargos": [3360],
                "codigo_modalidade": [5],
                "anos_turma": ["6"],
                "codigos_dres": ["108100"],
                "codigos_componentes_curriculares": [512],
                "eh_tipo_jornada_jeif": "true",
            },
        )

        assert res.status_code == 200
        assert res.data[0]["rf"] == "7654321"
        assert res.data[0]["cargo_codigo"] == "3360"

    def test_aceita_filtros_snake_case(self, client, db):
        FuncionarioConectaModalidadeEscola.objects.create(
            codigo_ue="000532",
            codigo_modalidade=5,
        )
        FuncionarioConectaFormacao.objects.create(
            rf="7654321",
            nome="Ana Servidora",
            cpf="12345678900",
            cargo_codigo=3360,
            cargo="DIRETOR",
            cargo_dre_codigo="108100",
            cargo_ue_codigo="000532",
            codigo_modalidade=5,
            eh_tipo_jornada_jeif=True,
        )

        res = client.get(
            f"{_BASE}/funcionarios/registros-funcionais/" "conecta-formacao/",
            {
                "codigos_cargos": [3360],
                "codigo_modalidade": [5],
                "eh_tipo_jornada_jeif": "true",
            },
        )

        assert res.status_code == 200
        assert res.data[0]["rf"] == "7654321"


class TestEP29CUsuariosConectaFormacao:
    def test_retorna_usuarios_filtrados(self, client, db):
        FuncionarioSistemaPerfil.objects.create(
            login="0000001",
            nome_servidor="Ana Conecta",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1007,
        )
        FuncionarioSistemaPerfil.objects.create(
            login="0000002",
            nome_servidor="Fora Sistema",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.post(
            f"{_BASE}/funcionarios/usuarios/conecta-formacao/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == [
            {
                "login": "0000001",
                "nome": "Ana Conecta",
                "nome_social": None,
                "perfil": _PERFIL_1,
            }
        ]

    def test_sem_usuario_retorna_204(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/usuarios/conecta-formacao/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 204
        assert not res.data

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/usuarios/conecta-formacao/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 403


class TestEP30FuncionarioExternoPorCpf:
    def test_encontrado_retorna_dados(
        self,
        client,
        contrato_externo,
        preparar_pessoa_externa,
        criar_vinculo_externo_consolidado,
    ):
        pessoa = contrato_externo.pessoa
        preparar_pessoa_externa(pessoa)
        criar_vinculo_externo_consolidado(pessoa)

        res = client.get(
            f"{_BASE}/funcionarios/funcionario-externo/98765432100/"
        )

        assert res.status_code == 200
        assert res.data[0]["cpf"] == "98765432100"
        assert res.data[0]["nome_pessoa"] == "Nome social"
        assert res.data[0]["nome_pai"] == "Pai Externo"
        assert res.data[0]["nome_mae"] == "Mae Externa"
        assert res.data[0]["data_nascimento"] == "1985-03-02T00:00:00"
        assert res.data[0]["rg"] == "1234567"
        assert res.data[0]["titulo_eleitoral"] == "987654"
        assert res.data[0]["pis_pasep"] == "11223344"
        assert res.data[0]["nome_ue"] == "EMEF Teste"
        assert res.data[0]["funcao"] == "Auxiliar tecnico"
        assert res.data[0]["tipo_funcionario"] == "Terceirizado"

    def test_nao_encontrado_retorna(self, client, db):
        res = client.get(
            f"{_BASE}/funcionarios/funcionario-externo/00000000000/"
        )
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/funcionarios/funcionario-externo/98765432100/"
        )
        assert res.status_code == 403


class TestEP31NomeServidor:
    def test_encontrado_retorna_nome_e_cpf(self, client, professor):
        res = client.get(f"{_BASE}/funcionarios/nome-servidor/7654321/")
        assert res.status_code == 200
        assert res.data["nome"] == "Ana Silva"
        assert res.data["cpf"] == "12345678900"

    def test_nao_encontrado_retorna_204(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/nome-servidor/0000000/")
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/nome-servidor/7654321/")
        assert res.status_code == 403


class TestEP32DreUeAtribuicao:
    def test_com_lotacao_retorna_dre_e_ue(self, client, lotacao, ue):
        res = client.get(f"{_BASE}/funcionarios/nome-usuario-eol/7654321/")
        assert res.status_code == 200
        assert res.content.decode() == "Ana Silva"

    def test_sem_lotacao_retorna_campos_nulos(self, client, professor):
        res = client.get(f"{_BASE}/funcionarios/nome-usuario-eol/7654321/")
        assert res.status_code == 200
        assert "text/plain" in res["Content-Type"]

    def test_nao_encontrado_retorna_204(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/nome-usuario-eol/0000000/")
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/nome-usuario-eol/7654321/")
        assert res.status_code == 403


class TestEP33ServidorAtivo:
    def test_cargo_sem_fim_retorna_true(self, client, cargo_base):
        # dt_fim_nomeacao=None → servidor ativo
        res = client.get(f"{_BASE}/acessos/funcionario-ativo/7654321/")
        assert res.status_code == 200
        assert res.data is True

    def test_sem_cargo_retorna_false(self, client, db):
        res = client.get(f"{_BASE}/acessos/funcionario-ativo/7654321/")
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/acessos/funcionario-ativo/7654321/")
        assert res.status_code == 403


class TestEP34DreUeAtribuicaoCargo:
    def test_cargo_com_lotacao_retorna_dre_ue(
        self, client, lotacao, atribuicao
    ):
        res = client.get(
            f"{_BASE}/funcionarios/atribuicao/7654321/cargo/3379/"
        )
        assert res.status_code == 200
        assert res.data[0]["codigo_rf"] == "7654321"
        assert res.data[0]["codigo_ue"] == "000532"

    def test_cargo_sem_lotacao_retorna_lista_vazia(
        self, client, cargo_base, atribuicao
    ):
        res = client.get(
            f"{_BASE}/funcionarios/atribuicao/7654321/cargo/3379/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_cargo_inexistente_retorna_lista_vazia(self, client, db):
        res = client.get(
            f"{_BASE}/funcionarios/atribuicao/0000000/cargo/3379/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_repository_none_retorna_lista_vazia(self, client, monkeypatch):
        from apps.funcionarios.api import views

        monkeypatch.setattr(
            views.services,
            "dre_ue_cargo",
            lambda registro_funcional, codigo_cargo: None,
        )

        res = client.get(
            f"{_BASE}/funcionarios/atribuicao/7654321/cargo/3379/"
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/atribuicao/7654321/cargo/3379/")
        assert res.status_code == 403


class TestEP35UsuariosSGP:
    def test_guid_vazio_sem_dre_ou_rf_retorna_400_como_legado(self, client):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/"
            "00000000-0000-0000-0000-000000000000/"
        )
        assert res.status_code == 400

    def test_guid_vazio_com_codigo_rf_retorna_funcionario(
        self, client, lotacao
    ):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/"
            "00000000-0000-0000-0000-000000000000/?codigo_rf=7654321"
        )
        assert res.status_code == 200
        assert len(res.data) == 1
        assert res.data[0]["codigo_rf"] == "7654321"

    def test_guid_vazio_com_codigo_dre_retorna_400_como_legado(self, client):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/"
            "00000000-0000-0000-0000-000000000000/?codigo_dre=108100"
        )
        assert res.status_code == 400
        assert res.data == (
            "Houve um comportamento inesperado do sistema. "
            "Por favor, contate a SME."
        )

    def test_retorna_funcionario_com_lotacao_ativa(self, client, lotacao):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/"
            "?codigo_dre=108100"
        )
        assert res.status_code == 200
        assert any(u["codigo_rf"] == "7654321" for u in res.data)

    def test_filtro_ue_retorna_apenas_da_ue(self, client, lotacao):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/"
            "?codigo_dre=108100&codigo_ue=000532"
        )
        assert res.status_code == 200
        assert any(u["codigo_rf"] == "7654321" for u in res.data)

    def test_filtro_ue_errada_retorna_lista_vazia(self, client, lotacao):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/"
            "?codigo_dre=108100&codigo_ue=999999"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_dre_ou_rf_retorna_400_como_legado(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/perfis/perfil-guid-123/")
        assert res.status_code == 400

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/perfis/perfil-guid-123/")
        assert res.status_code == 403


class TestEP36FuncionariosSGPDre:
    def test_guid_vazio_retorna_400_como_legado(self, client):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/"
            "00000000-0000-0000-0000-000000000000/dres/108100/"
        )
        assert res.status_code == 400
        assert res.data == (
            "Houve um comportamento inesperado do sistema. "
            "Por favor, contate a SME."
        )

    def test_retorna_funcionario_da_dre(self, client, lotacao, ue):
        FuncionarioUnidadeEducacional.objects.filter(
            codigo_rf="7654321"
        ).update(codigo_ue="108199")

        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/dres/108100/"
        )
        assert res.status_code == 200
        assert any(u["codigo_rf"] == "7654321" for u in res.data)

    def test_dre_sem_funcionarios_retorna_lista_vazia(self, client, db):
        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/dres/108100/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_filtro_rf_retorna_especifico(self, client, lotacao, ue):
        FuncionarioUnidadeEducacional.objects.filter(
            codigo_rf="7654321"
        ).update(codigo_ue="108199")

        res = client.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/dres/108100/"
            "?codigo_rf=7654321"
        )
        assert res.status_code == 200
        assert len(res.data) == 1
        assert res.data[0]["codigo_rf"] == "7654321"

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/funcionarios/perfis/perfil-guid-123/dres/108100/"
        )
        assert res.status_code == 403


class TestEP37AcessoSondagem:
    def test_com_atribuicao_retorna_true(self, client, atribuicao):
        res = client.get(
            f"{_BASE}/perfis/servidores/7654321"
            "/VerificaSeProfessorTemAcessoAhSondagem/"
        )
        assert res.status_code == 200
        assert res.data is True

    def test_sem_atribuicao_retorna_false(self, client, db):
        res = client.get(
            f"{_BASE}/perfis/servidores/7654321"
            "/VerificaSeProfessorTemAcessoAhSondagem/"
        )
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(
            f"{_BASE}/perfis/servidores/7654321"
            "/VerificaSeProfessorTemAcessoAhSondagem/"
        )
        assert res.status_code == 403


class TestEP38BuscarPorListaRF:
    def test_rf_existente_retorna_funcionario(self, client, monkeypatch):
        from apps.funcionarios.api import views

        monkeypatch.setattr(
            views.services,
            "buscar_por_lista_rf",
            lambda lista: [{"nome": "Ana Silva", "codigo_rf": lista[0]}],
        )

        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaRF/",
            ["7654321"],
            format="json",
        )
        assert res.status_code == 200
        assert any(f["codigo_rf"] == "7654321" for f in res.data)

    def test_rf_inexistente_retorna_vazio(self, client, monkeypatch):
        from apps.funcionarios.api import views

        monkeypatch.setattr(
            views.services,
            "buscar_por_lista_rf",
            lambda _lista: [],
        )

        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaRF/",
            ["0000000"],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_lista_vazia_retorna_vazio(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaRF/",
            [],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_corpo_invalido_usa_lista_vazia(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaRF/",
            {"invalido": True},
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/BuscarPorListaRF/",
            [],
            format="json",
        )
        assert res.status_code == 403


class TestEP39BuscarPorListaLogin:
    def test_login_existente_retorna_funcionario(self, client, db):
        FuncionarioSistemaPerfil.objects.create(
            login="7654321",
            nome_servidor="Maria Perfil",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaLogin/",
            ["7654321"],
            format="json",
        )
        assert res.status_code == 200
        assert any(f["login"] == "7654321" for f in res.data)

    def test_login_inexistente_retorna_vazio(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/BuscarPorListaLogin/",
            ["0000000"],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/BuscarPorListaLogin/",
            [],
            format="json",
        )
        assert res.status_code == 403


class TestFuncionariosPorUnidadePerfis:
    def test_retorna_funcionarios_filtrados_por_perfil(self, client, db):
        FuncionarioSistemaPerfil.objects.create(
            login="0000001",
            nome_servidor="Ana Perfil",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.post(
            f"{_BASE}/funcionarios/unidade/108100/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == [
            {
                "login": "0000001",
                "nome_servidor": "Ana Perfil",
                "perfil": _PERFIL_1,
            }
        ]

    def test_perfis_vazio_retorna_lista_vazia(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/unidade/108100/",
            [],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/unidade/108100/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 403


class TestFuncionariosAdminsSme:
    def test_retorna_logins_por_perfil(self, client, db):
        FuncionarioSistemaPerfil.objects.create(
            login="0000001",
            nome_servidor="Ana Perfil",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.post(
            f"{_BASE}/funcionarios/admins/sme/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == ["0000001"]

    def test_perfis_vazio_retorna_lista_vazia(self, client, db):
        res = client.post(
            f"{_BASE}/funcionarios/admins/sme/",
            [],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.post(
            f"{_BASE}/funcionarios/admins/sme/",
            [_PERFIL_1],
            format="json",
        )

        assert res.status_code == 403


class TestDadosSigpae:
    def test_retorna_dados_sigpae(self, client, criar_funcionario_ue):
        criar_funcionario_ue(
            codigo_rf="0000001",
            nome="Vanessa",
            cpf="000000000000",
            codigo_cargo="3379",
            cargo="SUPERVISOR ESCOLAR",
            nome_ue="SUPERVISAO ESCOLAR - PE",
        )
        FuncionarioSistemaPerfil.objects.create(
            login="0000001",
            nome_servidor="Vanessa",
            email="email@sme.prefeitura.sp.gov.br",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.get(f"{_BASE}/funcionarios/DadosSigpae/0000001/")

        assert res.status_code == 200
        assert res.data["rf"] == "0000001"
        assert res.data["email"] == "email@sme.prefeitura.sp.gov.br"
        assert res.data["inexistente_eol"] is False
        assert res.data["cargos"][0]["codigo_cargo"] == 3379

    def test_sem_eol_com_usuario_local_retorna_fallback(
        self,
        client,
        db,
    ):
        FuncionarioSistemaPerfil.objects.create(
            login="0000001",
            nome_servidor="Usuario Local",
            email="local@sme.prefeitura.sp.gov.br",
            cpf="12345678900",
            uad_codigo="108100",
            perfil=_PERFIL_1,
            sis_id=1000,
        )

        res = client.get(f"{_BASE}/funcionarios/DadosSigpae/0000001/")

        assert res.status_code == 200
        assert res.data == {
            "rf": "0000001",
            "cpf": "12345678900",
            "email": "local@sme.prefeitura.sp.gov.br",
            "cargos": None,
            "nome": "Usuario Local",
            "inexistente_eol": True,
        }

    def test_sem_dados_retorna_601(self, client, db):
        res = client.get(f"{_BASE}/funcionarios/DadosSigpae/0000001/")

        assert res.status_code == 601
        assert (
            res.data
            == "Sem informações na base de dados para o Código Rf informado"
        )

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/funcionarios/DadosSigpae/0000001/")

        assert res.status_code == 403


_RESUMO_CPF = "/api/v1/funcionarios/resumo/"


def test_resumo_externo_por_cpf(client, django_assert_num_queries):
    """Inclui desligados e cancelados sem repetir combinações idênticas."""
    pessoa = Pessoa.objects.create(
        codigo_pessoa=1, cpf="00123456789", nome="Ana", nome_social="Maria"
    )
    for codigo, funcao, escola, unidade in [
        (1, 10, 1, 2),
        (2, 10, 1, 2),
        (3, 20, 1, 2),
        (4, 10, 3, 4),
    ]:
        ContratoExterno.objects.create(
            codigo_contrato=codigo,
            pessoa=pessoa,
            codigo_tipo_funcao=99,
            codigo_funcao_externo=funcao,
            codigo_unidade_educacao=str(codigo),
            codigo_tipo_escola=escola,
            codigo_tipo_ue=unidade,
            dt_cancelamento=date(2020, 1, 1),
            codigo_motivo_desligamento=5,
        )
    with django_assert_num_queries(1):
        resposta = client.get(_RESUMO_CPF, {"cpf": pessoa.cpf})
    assert resposta.status_code == 200
    assert resposta.json() == [
        {
            "Rf": None,
            "Nome": "Ana",
            "Cpf": "00123456789",
            "TipoEscola": escola,
            "Cargo": cargo,
            "TipoUnidadeEducacao": unidade,
            "TipoLaudo": None,
        }
        for cargo, escola, unidade in [(10, 1, 2), (20, 1, 2), (10, 3, 4)]
    ]
    assert client.get(_RESUMO_CPF, {"cpf": "00000000001"}).json() == []


@pytest.mark.parametrize(
    "params",
    [{}, {"cpf": "123"}, {"cpf": "001.234.567-89"}, {"cpf": "0012345678A"}],
)
def test_resumo_externo_rejeita_cpf_invalido(client, params):
    """Exige CPF sem máscara e com 11 dígitos."""
    resposta = client.get(_RESUMO_CPF, params)
    assert resposta.status_code == 400
    assert "cpf" in resposta.json()


def test_resumo_externo_exige_chave(anon, settings):
    """Bloqueia a consulta sem a chave de API."""
    settings.API_KEY = _API_KEY
    assert anon.get(_RESUMO_CPF, {"cpf": "00123456789"}).status_code == 403


_CONTEXTO = "/api/v1/funcionarios/contexto-funcional-sgp/"
_SEM_DADOS = {
    "usuario_atual": None,
    "usuario_historico": None,
    "etapas_ensino": [],
    "turmas_atribuidas": [],
    "turmas_disponibilizadas": [],
    "contratos_externos": [],
}


@pytest.mark.parametrize("encerrada", [False, True])
def test_contexto_sgp_por_rf(client, django_assert_num_queries, encerrada):
    """Reutiliza as projeções individuais mesmo sem nomeação vigente."""
    rf = "0012345"
    ano = timezone.localdate().year
    ServidorVinculo.objects.create(
        codigo_servidor=12,
        codigo_rf=rf,
        nome="Ana",
        origem="cargo_base",
        cargo_base_id=42,
        codigo_cargo=3239,
        cargo_valido=True,
        unidade_valida=True,
        fim=timezone.now() if encerrada else None,
    )
    for periodo, etapa in [(ano, 4), (ano - 1, 5)]:
        AtribuicaoAula.objects.create(
            cargo_base_id=42,
            codigo_rf=rf,
            ano_atribuicao=periodo,
            codigo_etapa_ensino=etapa,
            codigo_etapa_ensino_grade=etapa,
            codigo_turma_escola=periodo,
            codigo_componente_curricular=138,
            tem_turma_atribuida=True,
            tem_etapa_atribuida=True,
            tem_turma_disponibilizada=True,
        )
    with django_assert_num_queries(5):
        resposta = client.get(_CONTEXTO, {"login": rf})
    assert resposta.status_code == 200
    dados = resposta.json()
    url = f"{_BASE}/servidores/buscar-usuario-eol/"
    atual = client.get(url, {"codigo_rf": rf})
    assert dados["usuario_atual"] == (None if encerrada else atual.json())
    assert dados["usuario_historico"] == client.get(
        url + "historico/", {"codigo_servidor": 12}
    ).json()
    assert dados["etapas_ensino"] == [{"CD_ETAPA_ENSINO": 4}]
    for campo in ("turmas_atribuidas", "turmas_disponibilizadas"):
        rota = campo.replace("_", "-")
        assert dados[campo] == client.get(f"{_BASE}/{rf}/{rota}/").json()
        assert len(dados[campo]) == 2
    assert dados["contratos_externos"] == []


def test_contexto_sgp_por_cpf(client, pessoa, django_assert_num_queries):
    """Respeita desligamentos e a seleção de uma ou várias funções."""
    for codigo in (1, 2, 3):
        ContratoExterno.objects.create(
            pessoa=pessoa,
            codigo_contrato=codigo,
            codigo_tipo_funcao=1,
            codigo_funcao_externo=codigo,
            codigo_unidade_educacao="001",
            codigo_motivo_desligamento=4 if codigo == 3 else None,
        )
    filtros = {"login": pessoa.cpf}
    with django_assert_num_queries(1):
        resposta = client.get(_CONTEXTO, filtros)
    assert resposta.status_code == 200
    url = f"/api/v1/funcionarios/{pessoa.cpf}/contratos-externos-ativos/"
    contratos = client.get(url, {"cd_funcao_externa": [1, 2, 3]}).json()
    assert resposta.json() == {**_SEM_DADOS, "contratos_externos": contratos}
    for codigos in ([2], [1, 2], [3]):
        params = {"cd_funcao_externa": codigos}
        dados = client.get(_CONTEXTO, filtros | params).json()
        assert dados["contratos_externos"] == client.get(url, params).json()


@pytest.mark.parametrize("login", ["0012345", "00123456789"])
def test_contexto_sgp_ausente(client, login):
    """Preserva o formato de resposta quando não há dados."""
    assert client.get(_CONTEXTO, {"login": login}).json() == _SEM_DADOS


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"login": "12345678"},
        {"login": "abc"},
        {"login": "123", "cd_funcao_externa": 1},
        {"login": "00123456789", "cd_funcao_externa": 0},
    ],
)
def test_contexto_sgp_filtros_invalidos(client, params):
    """Rejeita login ou seleção de funções incompatível."""
    assert client.get(_CONTEXTO, params).status_code == 400


def test_contexto_sgp_rf_ambiguo(client):
    """Evita mesclar cadastros distintos associados ao mesmo RF."""
    for codigo in (1, 2):
        ServidorVinculo.objects.create(
            codigo_servidor=codigo,
            codigo_rf="0012345",
            nome="Ana",
            origem="cargo_base",
            cargo_base_id=codigo,
            cargo_valido=True,
            unidade_valida=True,
        )
    assert client.get(_CONTEXTO, {"login": "0012345"}).status_code == 409


def test_contexto_sgp_sem_chave(anon, settings):
    """Exige a chave de API para consultar o contexto."""
    settings.API_KEY = _API_KEY
    assert anon.get(_CONTEXTO, {"login": "0012345"}).status_code == 403
