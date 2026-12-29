"""Testes das views do domínio de professores."""

from datetime import date, datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.professores.models import (
    AtribuicaoAula,
    CargoBaseServidor,
    ServidorVinculo,
)
from conftest import date_to_ticks

pytestmark = pytest.mark.django_db

_BASE = "/api/v1"
_URL_USUARIO_EOL = f"{_BASE}/professores/servidores/buscar-usuario-eol/"

_TICK_2024_02_02 = date_to_ticks(date(2024, 2, 2))
_TICK_2024_01_31 = date_to_ticks(date(2024, 1, 31))


def test_etapas_ensino_retorna_apenas_codigos_distintos(client):
    """Verifique os códigos distintos de etapa e o filtro de ano.

    Args:
        client: Cliente HTTP de testes autenticado por chave de API.
    """
    rf = "0123456"
    AtribuicaoAula.objects.bulk_create(
        [
            AtribuicaoAula(
                cargo_base_id=999,
                cargo_professor=False,
                codigo_rf=codigo_rf,
                ano_atribuicao=ano,
                codigo_etapa_ensino=etapa,
                tem_etapa_atribuida=tem_etapa,
            )
            for codigo_rf, ano, etapa, tem_etapa in [
                (rf, 2024, 4, True),
                (rf, 2025, 4, True),
                (f" {rf} ", 2025, 2, True),
                (rf, 2025, 8, False),
                ("0999999", 2025, 9, True),
            ]
        ]
    )
    url = reverse("professor-etapas-ensino", kwargs={"codigo_rf": rf})

    resposta = client.get(url)
    assert resposta.status_code == 200
    assert resposta.json() == [{"CD_ETAPA_ENSINO": 2}, {"CD_ETAPA_ENSINO": 4}]

    resposta = client.get(url, {"ano_atribuicao": 2024, "ano_letivo": 2025})
    assert resposta.status_code == 200
    assert resposta.json() == [{"CD_ETAPA_ENSINO": 4}]


def test_turmas_atribuidas_retorna_campos_legados(client):
    """Verifique os campos legados, as atribuições repetidas e o filtro anual.

    Args:
        client: Cliente HTTP de testes autenticado por chave de API.
    """
    rf = "0123456"
    inicio = timezone.make_aware(datetime(2025, 2, 3, 8))
    fim_turma = timezone.make_aware(datetime(2025, 12, 19, 18))
    atribuicao = {
        "cargo_base_id": 999,
        "cargo_professor": False,
        "codigo_turma_escola": 2112345,
        "descricao_turma_escola": "1A",
        "data_inicio_atribuicao": inicio,
        "data_fim_turma": fim_turma,
        "ano_atribuicao": 2025,
        "codigo_rf": f" {rf} ",
        "codigo_componente_curricular": 138,
        "tem_turma_atribuida": True,
    }
    AtribuicaoAula.objects.bulk_create(
        [
            AtribuicaoAula(**atribuicao),
            AtribuicaoAula(**atribuicao),
            AtribuicaoAula(
                **(
                    atribuicao
                    | {
                        "codigo_turma_escola": 2112346,
                        "ano_atribuicao": 2024,
                        "data_inicio_atribuicao": None,
                        "data_fim_turma": None,
                    }
                )
            ),
            AtribuicaoAula(**(atribuicao | {"codigo_rf": "0999999"})),
            AtribuicaoAula(
                **(
                    atribuicao
                    | {
                        "tem_turma_atribuida": False,
                        "tem_etapa_atribuida": True,
                        "codigo_etapa_ensino": 4,
                    }
                )
            ),
        ]
    )
    url = reverse("professor-turmas-atribuidas", kwargs={"codigo_rf": rf})

    resposta = client.get(url, {"ano_atribuicao": 2025, "ano_letivo": 2024})
    assert resposta.status_code == 200
    esperado = {
        "CodigoTurma": 2112345,
        "NomeTurma": "1A",
        "an_letivo": 2025,
        "DataInicioAtribuicao": inicio.isoformat(),
        "DataFimAtribuicao": fim_turma.isoformat(),
        "DataFimTurma": fim_turma.isoformat(),
        "AnoAtribuicao": 2025,
        "CodigoRF": rf,
        "DisciplinaId": 138,
    }
    assert resposta.json() == [esperado, esperado]

    resposta = client.get(url)
    assert resposta.status_code == 200
    assert resposta.json() == [
        esperado,
        esperado,
        {
            **esperado,
            "CodigoTurma": 2112346,
            "an_letivo": 2024,
            "AnoAtribuicao": 2024,
            "DataInicioAtribuicao": None,
            "DataFimAtribuicao": None,
            "DataFimTurma": None,
        },
    ]


@pytest.mark.parametrize(
    "etapa_grade, tipo_turma, tipo_escola, inicio_turma, classificacao",
    [
        (7, 1, 28, date(2025, 7, 1), ("EJA", 3, 2)),
        (7, 3, 28, date(2025, 7, 1), ("EJA", 1, 2)),
        (7, 1, 28, date(2025, 6, 30), ("EJA", 3, 1)),
        (7, None, 28, None, ("EJA", 3, 1)),
        (1, 1, 1, None, ("Infantil", 1, 0)),
        (4, 1, 1, None, ("Fundamental", 5, 0)),
        (6, 1, 1, None, ("Médio", 6, 0)),
    ],
)
def test_turmas_disponibilizadas_retorna_campos_legados_distintos(
    client, etapa_grade, tipo_turma, tipo_escola, inicio_turma, classificacao
):
    """Verifique a classificação, os itens distintos e o filtro por ano letivo.

    Args:
        client: Cliente HTTP de testes autenticado por chave de API.
        etapa_grade: Código da etapa de ensino da grade.
        tipo_turma: Código do tipo de turma, que pode ser nulo.
        tipo_escola: Código do tipo de escola.
        inicio_turma: Data de início da turma ou ``None``.
        classificacao: Tupla esperada com o nome e o código da modalidade
            e o semestre.
    """
    rf = "0123456"
    dados_turma = {
        "cargo_base_id": 999,
        "cargo_professor": False,
        "ano_escolar": "2",
        "modalidade": "Fundamental",
        "codigo_modalidade": 5,
        "semestre": 0,
        "ano_serie_disponibilizada": "3",
        "codigo_etapa_ensino": 4,
        "codigo_tipo_turma": tipo_turma,
        "codigo_tipo_escola": tipo_escola,
        "dt_inicio_turma": inicio_turma,
        "codigo_turma_escola": 2112345,
        "descricao_turma_escola": "3A",
        "codigo_componente_curricular": 138,
        "tem_turma_atribuida": True,
    }
    AtribuicaoAula.objects.bulk_create(
        [
            AtribuicaoAula(
                **dados_turma,
                codigo_rf=codigo_rf,
                ano_atribuicao=ano,
                tem_turma_disponibilizada=disponibilizada,
                codigo_etapa_ensino_grade=etapa,
            )
            for codigo_rf, ano, disponibilizada, etapa in [
                (rf, 2025, True, etapa_grade),
                (f" {rf} ", 2025, True, etapa_grade),
                (rf, 2024, True, etapa_grade),
                (rf, 2026, False, etapa_grade),
                ("0999999", 2027, True, etapa_grade),
            ]
        ]
    )
    url = reverse(
        "professor-turmas-disponibilizadas", kwargs={"codigo_rf": rf}
    )
    modalidade, codigo_modalidade, semestre = classificacao
    esperado = {
        "Ano": "3",
        "AnoLetivo": 2025,
        "Codigo": 2112345,
        "Modalidade": modalidade,
        "CodigoModalidade": codigo_modalidade,
        "NomeTurma": "3A",
        "Semestre": semestre,
    }

    resposta = client.get(url, {"ano_letivo": 2025, "ano_atribuicao": 2024})
    assert resposta.status_code == 200
    assert resposta.json() == [esperado]

    resposta = client.get(url)
    assert resposta.status_code == 200
    assert resposta.json() == [{**esperado, "AnoLetivo": 2024}, esperado]


@pytest.mark.parametrize(
    ("rota", "filtro"),
    [
        ("professor-etapas-ensino", "ano_atribuicao"),
        ("professor-turmas-atribuidas", "ano_atribuicao"),
        ("professor-turmas-disponibilizadas", "ano_letivo"),
    ],
)
def test_consultas_por_rf_validam_ano_resultado_vazio_e_autenticacao(
    client, anon, rota, filtro
):
    """Verifique os status 400, 204 e 403 nas consultas por RF.

    Args:
        client: Cliente HTTP de testes autenticado por chave de API.
        anon: Cliente HTTP de testes sem autenticação.
        rota: Nome da rota consultada.
        filtro: Nome do parâmetro de ano aceito pela rota.
    """
    url = reverse(rota, kwargs={"codigo_rf": "0123456"})

    resposta = client.get(url, {filtro: 0})
    assert resposta.status_code == 400
    assert filtro in resposta.json()

    resposta = client.get(url, {filtro: 2025})
    assert resposta.status_code == 204
    assert resposta.content == b""

    assert anon.get(url).status_code == 403


def test_turmas_por_rf_preservam_recorte_da_rota_preexistente(
    client, cargo_base
):
    """Verifique o tratamento de outro cargo nas duas rotas de turmas.

    A rota de atribuições do servidor inclui a turma. A rota de turmas do
    professor retorna uma lista vazia para esse cargo.

    Args:
        client: Cliente HTTP de testes autenticado por chave de API.
        cargo_base: Cargo base que fornece o RF e o vínculo da atribuição.
    """
    rf = cargo_base.professor.codigo_rf
    AtribuicaoAula.objects.create(
        cargo_base=cargo_base,
        codigo_rf=rf,
        cargo_professor=False,
        tem_turma_atribuida=True,
        codigo_turma_escola=2112345,
        ano_atribuicao=2025,
        codigo_componente_curricular=138,
    )
    kwargs = {"codigo_rf": rf}

    resposta = client.get(
        reverse("professor-turmas-atribuidas", kwargs=kwargs)
    )
    assert resposta.status_code == 200
    assert resposta.json()[0]["CodigoTurma"] == 2112345

    resposta = client.get(
        reverse("turmas-atribuidas-todos-anos", kwargs=kwargs)
    )
    assert resposta.status_code == 200
    assert resposta.json() == []


class TestObservabilidadeEndpoints:
    def test_preserva_request_id_no_endpoint(self, client, atribuicao):
        """Verifica propagação de X-Request-ID em resposta de endpoint."""
        client.credentials(
            HTTP_X_API_KEY="test-key",
            HTTP_X_REQUEST_ID="req-endpoint-123",
        )

        res = client.get(
            f"{_BASE}/professores/escolas/000532/professores/2024/"
        )

        assert res.status_code == 200
        assert res["X-Request-ID"] == "req-endpoint-123"


class TestEP01BuscaProfessores:
    def test_com_ano_retorna_lista_com_professor(
        self, client, professor_escola_ano
    ):
        """Verifica com ano retorna lista com professor."""
        res = client.get(
            f"{_BASE}/professores/escolas/000532/professores/2024/"
        )
        assert res.status_code == 200
        assert any(p["codigo_rf"] == 7654321 for p in res.data)

    def test_sem_ano_retorna_lista(self, client, professor_escola_ano):
        """Verifica sem ano retorna lista."""
        res = client.get(f"{_BASE}/professores/escolas/000532/professores/")
        assert res.status_code == 200
        assert isinstance(res.data, list)

    def test_escola_sem_atribuicoes_retorna_lista_vazia(self, client, db):
        """Verifica escola sem atribuicoes retorna lista vazia."""
        res = client.get(
            f"{_BASE}/professores/escolas/999999/professores/2024/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/escolas/000532/professores/2024/")
        assert res.status_code == 403


class TestEP02TurmasAtribuidasEscola:
    def test_sem_rf_retorna_turma_efetiva(self, client, atribuicao):
        """Verifica sem RF retorna turma efetiva."""
        res = client.get(
            f"{_BASE}/professores/escolas/000532/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": 2112345,
                "nome_turma": "1A",
                "componente_curricular": "Matematica",
                "data_inicio_atribuicao": "02/01/2024 00:00:00",
                "data_fim_atribuicao": None,
                "data_inicio_turma": None,
                "ano": "1",
                "etapa_ensino": 1,
            }
        ]

    def test_com_rf_retorna_turma_efetiva(self, client, atribuicao):
        """Verifica com RF retorna turma efetiva."""
        res = client.get(
            f"{_BASE}/professores/7654321/escolas/000532"
            "/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": 2112345,
                "nome_turma": "1A",
                "componente_curricular": "Matematica",
                "data_inicio_atribuicao": "02/01/2024 00:00:00",
                "data_fim_atribuicao": None,
                "data_inicio_turma": None,
                "ano": "1",
                "etapa_ensino": 1,
            }
        ]

    def test_com_atribuicao_externa(self, client, atribuicao_externa):
        """Verifica com atribuicao externa."""
        res = client.get(
            f"{_BASE}/professores/98765432100/escolas/000532"
            "/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": 2112345,
                "nome_turma": "1A",
                "componente_curricular": "Matematica",
                "data_inicio_atribuicao": "02/01/2024 00:00:00",
                "data_fim_atribuicao": None,
                "data_inicio_turma": None,
                "ano": "1",
                "etapa_ensino": 1,
            }
        ]

    def test_sem_atribuicao_retorna_lista_vazia(self, client, db):
        """Verifica sem atribuicao retorna lista vazia."""
        res = client.get(
            f"{_BASE}/professores/0000000/escolas/000532"
            "/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/escolas/000532"
            "/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 403


class TestEP03EP04TurmasAtribuidas:
    def test_todas_as_turmas_retorna_lista(
        self, client, atribuicao_ano_corrente
    ):
        """Verifica todas as turmas retorna lista."""
        res = client.get(f"{_BASE}/professores/7654321/turmas/")
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": 2112345,
                "nome_turma": "1A",
                "codigo_serie_grade": None,
                "componente_curricular": "Matematica",
                "codigo_unidade_educacao": "000532",
                "ano": "1",
                "etapa_ensino": 1,
                "data_atribuicao": (f"01/01/{date.today().year} 00:00:00"),
                "data_disponibilizacao": None,
                "data_inicio_turma": None,
            }
        ]

    def test_todas_sem_atribuicao_retorna_vazia(self, client, db):
        """Verifica todas sem atribuicao retorna vazia."""
        res = client.get(f"{_BASE}/professores/0000000/turmas/")
        assert res.status_code == 200
        assert res.data == []

    def test_por_ano_com_atribuicao_retorna_lista(self, client, atribuicao):
        """Verifica por ano com atribuicao retorna lista."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/anos_letivos/2024/"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": 2112345,
                "nome_turma": "1A",
                "codigo_serie_grade": None,
                "componente_curricular": "Matematica",
                "codigo_unidade_educacao": "000532",
                "ano": "1",
                "etapa_ensino": 1,
                "data_atribuicao": "02/01/2024 00:00:00",
                "data_disponibilizacao": None,
                "data_inicio_turma": None,
                "ano_letivo": "2024",
                "data_inicio_atribuicao": "2024-02-01T00:00:00",
                "data_fim_atribuicao": None,
                "data_fim_turma": None,
                "ano_atribuicao": 2024,
                "codigo_rf": "7654321",
                "disciplina_id": "138",
                "disciplina_nome": "Matematica",
                "disciplinas_agrupadas_ids": None,
                "nome_professor": "Ana Silva",
            }
        ]

    def test_por_ano_errado_retorna_vazia(self, client, atribuicao):
        """Verifica por ano errado retorna vazia."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/anos_letivos/2099/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_todos_anos_retorna_atribuicao_sem_filtrar_ano(
        self, client, atribuicao
    ):
        """Verifica consulta detalhada sem recorte de ano letivo."""
        res = client.get(f"{_BASE}/professores/7654321/turmas/anos_letivos/")

        assert res.status_code == 200
        assert len(res.data) == 1
        assert res.data[0]["ano_letivo"] == "2024"
        assert res.data[0]["ano_atribuicao"] == 2024

    def test_todos_anos_sem_api_key_retorna_403(self, anon):
        """Verifica autenticação na consulta sem recorte anual."""
        res = anon.get(f"{_BASE}/professores/7654321/turmas/anos_letivos/")

        assert res.status_code == 403

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/7654321/turmas/")
        assert res.status_code == 403


class TestEP05ObterNomePeloRF:
    def test_encontrado_retorna_200_com_nome(self, client, professor):
        """Verifica retorno do nome quando professor existe."""
        res = client.get(f"{_BASE}/professores/7654321/")
        assert res.status_code == 200
        assert res.content.decode() == "Ana Silva"

    def test_nao_encontrado_retorna_204(self, client, db):
        """Verifica ausência de professor."""
        res = client.get(f"{_BASE}/professores/0000000/")
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/7654321/")
        assert res.status_code == 403


class TestEP06BuscarPorRf:
    def test_sem_atribuicao_retorna_204(self, client, professor):
        """Verifica que professor sem atribuicao no ano retorna 204."""
        res = client.get(f"{_BASE}/professores/7654321/BuscarPorRf/2024/")
        assert res.status_code == 204

    def test_com_atribuicao_retorna_turma(self, client, atribuicao):
        """Verifica com atribuicao retorna turma."""
        res = client.get(f"{_BASE}/professores/7654321/BuscarPorRf/2024/")
        assert res.status_code == 200
        assert "codigo_rf" in res.data

    def test_com_atribuicao_retorna_nome(self, client, atribuicao):
        """Verifica que atribuicao no ano retorna nome."""
        res = client.get(f"{_BASE}/professores/7654321/BuscarPorRf/2024/")
        assert res.status_code == 200
        assert res.data["nome"] == "Ana Silva"

    def test_nao_encontrado_retorna_204(self, client, db):
        """Verifica ausência de professor."""
        res = client.get(f"{_BASE}/professores/0000000/BuscarPorRf/2024/")
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/7654321/BuscarPorRf/2024/")
        assert res.status_code == 403


class TestEP07BuscarPorRfDreUe:
    def test_encontrado_sem_filtro_retorna_200(self, client, atribuicao):
        """Com atribuição no ano e sem filtro, retorna o professor."""
        res = client.get(f"{_BASE}/professores/7654321/BuscarPorRfDreUe/2024/")
        assert res.status_code == 200
        assert res.data["codigo_rf"] == "7654321"

    def test_filtro_ue_correto_retorna_dados(
        self, client, atribuicao, lotacao
    ):
        """Verifica filtro UE correto retorna dados."""
        res = client.get(
            f"{_BASE}/professores/7654321/BuscarPorRfDreUe/2024/?ue_id=000532"
        )
        assert res.status_code == 200
        assert res.data["codigo_rf"] == "7654321"

    def test_filtro_ue_errado_nao_encontra_atribuicao(
        self, client, professor, atribuicao
    ):
        """UE errada sem outros cargos não encontra atribuição."""
        res = client.get(
            f"{_BASE}/professores/7654321/BuscarPorRfDreUe/2024/?ue_id=999999"
        )
        assert res.status_code == 204

    def test_buscar_outros_cargos_ignora_filtro_ue(
        self, client, professor, atribuicao
    ):
        """Com buscar_outros_cargos, o escopo de UE é ignorado."""
        res = client.get(
            f"{_BASE}/professores/7654321/BuscarPorRfDreUe/2024/"
            "?ue_id=999999&buscar_outros_cargos=true"
        )
        assert res.status_code == 200
        assert res.data["codigo_rf"] == "7654321"

    def test_fallback_externo_por_cpf(self, client, contrato_externo):
        """Sem atribuição efetiva, cai no contrato externo por CPF."""
        res = client.get(
            f"{_BASE}/professores/98765432100/BuscarPorRfDreUe/2024/"
        )
        assert res.status_code == 200
        assert res.data["codigo_rf"] == "98765432100"

    def test_ano_zero_retorna_400(self, client, db):
        """Ano letivo igual a zero retorna 400."""
        res = client.get(f"{_BASE}/professores/7654321/BuscarPorRfDreUe/0/")
        assert res.status_code == 400

    def test_nao_encontrado_retorna_204(self, client, db):
        """Verifica ausência de professor."""
        res = client.get(f"{_BASE}/professores/0000000/BuscarPorRfDreUe/2024/")
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/7654321/BuscarPorRfDreUe/2024/")
        assert res.status_code == 403


class TestEP08AutoComplete:
    def test_retorna_lista_com_professor(self, client, atribuicao):
        """Verifica retorna lista com professor."""
        res = client.get(f"{_BASE}/professores/2024/AutoComplete/108100/")
        assert res.status_code == 200
        assert any(p["codigo_rf"] == "7654321" for p in res.data)

    def test_filtro_nome_retorna_correspondente(self, client, atribuicao):
        """Verifica filtro nome retorna correspondente."""
        res = client.get(
            f"{_BASE}/professores/2024/AutoComplete/108100/?nome=Ana"
        )
        assert res.status_code == 200
        assert len(res.data) >= 1
        assert res.data[0]["nome_servidor"] == "Ana Silva"

    def test_filtro_nome_sem_match_retorna_vazio(self, client, atribuicao):
        """Verifica filtro nome sem match retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/2024/AutoComplete/108100/?nome=Zzzz"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_atribuicao_retorna_vazio(self, client, db):
        """Verifica sem atribuicao retorna vazio."""
        res = client.get(f"{_BASE}/professores/2024/AutoComplete/108100/")
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/2024/AutoComplete/108100/")
        assert res.status_code == 403


class TestEP09BuscarPorListaRF:
    def test_rf_com_atribuicao_retorna_professor(self, client, atribuicao):
        """Verifica RF com atribuicao retorna professor."""
        res = client.post(
            f"{_BASE}/professores/2024/BuscarPorListaRF/",
            ["7654321"],
            format="json",
        )
        assert res.status_code == 200
        assert any(p["codigo_rf"] == "7654321" for p in res.data)

    def test_uma_entrada_por_turma_e_ignora_cancelada(self, client, professor):
        """Verifica deduplicacao de turma e exclusao de cancelada."""
        cargo = CargoBaseServidor.objects.create(
            professor=professor,
            codigo_cargo=3379,
            descricao_cargo="Professor",
            dt_posse=date(2020, 1, 1),
        )
        AtribuicaoAula.objects.create(
            cargo_base=cargo,
            codigo_unidade_educacao="000532",
            codigo_turma_escola=2112345,
            codigo_grade=100,
            codigo_componente_curricular=138,
            ano_atribuicao=2024,
            dt_atribuicao_aula=date(2024, 2, 1),
        )
        AtribuicaoAula.objects.create(
            cargo_base=cargo,
            codigo_unidade_educacao="000532",
            codigo_turma_escola=2112345,
            codigo_grade=100,
            codigo_componente_curricular=139,
            ano_atribuicao=2024,
            dt_atribuicao_aula=date(2024, 2, 1),
        )
        AtribuicaoAula.objects.create(
            cargo_base=cargo,
            codigo_unidade_educacao="000999",
            codigo_turma_escola=2112346,
            codigo_grade=100,
            codigo_componente_curricular=138,
            ano_atribuicao=2024,
            dt_atribuicao_aula=date(2024, 2, 1),
            dt_cancelamento=date(2024, 6, 1),
        )

        res = client.post(
            f"{_BASE}/professores/2024/BuscarPorListaRF/",
            ["7654321"],
            format="json",
        )

        assert res.status_code == 200
        entradas = [p for p in res.data if p["codigo_rf"] == "7654321"]
        assert len(entradas) == 1
        assert set(entradas[0].keys()) == {"codigo_rf", "nome"}

    def test_rf_sem_atribuicao_retorna_vazio(self, client, professor):
        """Verifica RF sem atribuicao retorna vazio."""
        res = client.post(
            f"{_BASE}/professores/2099/BuscarPorListaRF/",
            ["7654321"],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_lista_vazia_retorna_vazio(self, client, db):
        """Verifica lista vazia retorna vazio."""
        res = client.post(
            f"{_BASE}/professores/2024/BuscarPorListaRF/",
            [],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == []

    def test_ano_zero_retorna_400(self, client, db):
        """Ano letivo igual a zero retorna 400."""
        res = client.post(
            f"{_BASE}/professores/0/BuscarPorListaRF/",
            ["7654321"],
            format="json",
        )
        assert res.status_code == 400

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.post(
            f"{_BASE}/professores/2024/BuscarPorListaRF/",
            [],
            format="json",
        )
        assert res.status_code == 403


class TestEP10VerificarValidade:
    def test_com_cargo_ativo_retorna_true(self, client, cargo_base):
        """Verifica com cargo ativo retorna true."""
        res = client.get(f"{_BASE}/professores/7654321/validade/")
        assert res.status_code == 200
        assert res.data is True

    def test_com_cargo_ativo_situacao_diferente_de_6_retorna_true(
        self, client, professor
    ):
        """Verifica com cargo ativo situacao diferente de 6 retorna true."""
        CargoBaseServidor.objects.create(
            professor=professor,
            codigo_cargo=3379,
            situacao_funcional=1,
            dt_posse=date(2020, 1, 1),
        )

        res = client.get(f"{_BASE}/professores/7654321/validade/")

        assert res.status_code == 200
        assert res.data is True

    def test_com_cargo_encerrado_retorna_false(self, client, professor):
        """Verifica com cargo encerrado retorna false."""
        CargoBaseServidor.objects.create(
            professor=professor,
            codigo_cargo=3379,
            situacao_funcional=6,
            dt_posse=date(2020, 1, 1),
            dt_fim_nomeacao=date(2024, 1, 1),
        )

        res = client.get(f"{_BASE}/professores/7654321/validade/")

        assert res.status_code == 200
        assert res.data is False

    def test_sem_cargo_retorna_false(self, client, db):
        """Verifica sem cargo retorna false."""
        res = client.get(f"{_BASE}/professores/7654321/validade/")
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/7654321/validade/")
        assert res.status_code == 403


class TestEP11UnidadesAtribuicaoValida:
    _URL = f"{_BASE}/professores/7654321/unidades-atribuicao/"

    @staticmethod
    def _atribuir_cargo_3239(
        professor,
        *,
        dt_fim_nomeacao=None,
        dt_cancelamento=None,
        codigo_ue="000532",
    ):
        cargo = CargoBaseServidor.objects.create(
            professor=professor,
            codigo_cargo=3239,
            situacao_funcional=6,
            dt_posse=date(2020, 1, 1),
            dt_fim_nomeacao=dt_fim_nomeacao,
        )
        return AtribuicaoAula.objects.create(
            cargo_base=cargo,
            codigo_unidade_educacao=codigo_ue,
            codigo_turma_escola=2112345,
            codigo_grade=100,
            codigo_componente_curricular=138,
            ano_atribuicao=2024,
            dt_atribuicao_aula=date(2024, 2, 1),
            dt_cancelamento=dt_cancelamento,
        )

    def test_cargo_3239_valido_retorna_ue(self, client, professor):
        """Atribuição cargo 3239 vigente retorna a UE."""
        self._atribuir_cargo_3239(professor)
        res = client.get(self._URL)
        assert res.status_code == 200
        assert res.data["codigo_rf"] == "7654321"
        assert res.data["codigos_ue"] == ["000532"]

    def test_cargo_diferente_de_3239_nao_retorna(self, client, atribuicao):
        """Atribuição em cargo != 3239 (fixture cargo 3379) não entra."""
        res = client.get(self._URL)
        assert res.status_code == 200
        assert res.data["codigos_ue"] == []

    def test_atribuicao_cancelada_nao_retorna(self, client, professor):
        """Atribuição cancelada não entra (paridade com dt_cancelamento)."""
        self._atribuir_cargo_3239(professor, dt_cancelamento=date(2024, 6, 1))
        res = client.get(self._URL)
        assert res.status_code == 200
        assert res.data["codigos_ue"] == []

    def test_nomeacao_encerrada_nao_retorna(self, client, professor):
        """Nomeação encerrada não entra (paridade com dt_fim_nomeacao)."""
        self._atribuir_cargo_3239(professor, dt_fim_nomeacao=date(2024, 1, 1))
        res = client.get(self._URL)
        assert res.status_code == 200
        assert res.data["codigos_ue"] == []

    def test_sem_atribuicao_retorna_vazio(self, client, db):
        """Sem atribuição retorna lista vazia."""
        res = client.get(self._URL)
        assert res.status_code == 200
        assert res.data["codigos_ue"] == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(self._URL)
        assert res.status_code == 403


class TestEP12AtribuicaoStatus:
    def test_com_atribuicao_retorna_true(self, client, atribuicao):
        """Verifica com atribuicao retorna true."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345/atribuicao/status/"
        )
        assert res.status_code == 200
        assert res.data["ano_atribuicao"] == 2024

    def test_sem_atribuicao_retorna_false(self, client, db):
        """Verifica sem atribuicao retorna false."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345/atribuicao/status/"
        )
        assert res.status_code == 200
        assert res.data["ano_atribuicao"] is None

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/turmas/2112345/atribuicao/status/"
        )
        assert res.status_code == 403


class TestEP13AtribuicaoVerificarData:
    def test_sem_data_retorna_true_se_existe(self, client, atribuicao):
        """Verifica sem data retorna true se existe."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/atribuicao/verificar/data/"
        )
        assert res.status_code == 200
        assert res.data is True

    def test_data_apos_inicio_retorna_true(self, client, atribuicao):
        """Verifica data apos inicio retorna true."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/atribuicao/verificar/data/"
            "?data_consulta=2024-06-01"
        )
        assert res.status_code == 200
        assert res.data is True

    def test_data_antes_do_inicio_retorna_false(self, client, atribuicao):
        """Verifica data antes do inicio retorna false."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/atribuicao/verificar/data/"
            "?data_consulta=2024-01-31"
        )
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/atribuicao/verificar/data/"
        )
        assert res.status_code == 403


class TestEP14AtribuicaoDisciplinaData:
    def test_retorna_true_quando_existe(self, client, atribuicao):
        """Verifica retorna true quando existe."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/data/"
        )
        assert res.status_code == 200
        assert res.data is True

    def test_data_antes_retorna_false(self, client, atribuicao):
        """Verifica data antes retorna false."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/data/"
            "?data_consulta=2024-01-31"
        )
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/data/"
        )
        assert res.status_code == 403


class TestEP15AtribuicaoDisciplinaDataTick:
    def test_tick_apos_atribuicao_retorna_true(self, client, atribuicao):
        """Verifica tick apos atribuicao retorna true."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/datatick/"
            f"?data_consulta_tick={_TICK_2024_02_02}"
        )
        assert res.status_code == 200
        assert res.data is True

    def test_tick_antes_atribuicao_retorna_false(self, client, atribuicao):
        """Verifica tick antes atribuicao retorna false."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/datatick/"
            f"?data_consulta_tick={_TICK_2024_01_31}"
        )
        assert res.status_code == 200
        assert res.data is False

    def test_sem_tick_retorna_400(self, client, atribuicao):
        """Verifica validação de tick obrigatório."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/datatick/"
        )
        assert res.status_code == 400

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/verificar/datatick/"
        )
        assert res.status_code == 403


class TestEP16AtribuicaoRecorrenciaDatas:
    def test_retorna_lista_com_resultado_correto(self, client, atribuicao):
        """Verifica retorna lista com resultado correto."""
        url = (
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/recorrencia/verificar/datas/"
            f"?data_ticks={_TICK_2024_02_02}&data_ticks={_TICK_2024_01_31}"
        )
        res = client.get(url)
        assert res.status_code == 200
        assert len(res.data) == 2
        resultados = {item["pode_persistir"] for item in res.data}
        assert True in resultados
        assert False in resultados

    def test_sem_ticks_retorna_400(self, client, atribuicao):
        """Verifica validação de ticks obrigatórios."""
        res = client.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/recorrencia/verificar/datas/"
        )
        assert res.status_code == 400

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/7654321/turmas/2112345"
            "/disciplinas/138/atribuicao/recorrencia/verificar/datas/"
        )
        assert res.status_code == 403


class TestEP17AtribuicaoTurmasLista:
    def test_turma_com_atribuicao_retorna_true(self, client, atribuicao):
        """Verifica turma com atribuicao retorna true."""
        atribuicao.codigo_motivo_disponibilizacao = 34
        atribuicao.save(update_fields=["codigo_motivo_disponibilizacao"])

        res = client.post(
            f"{_BASE}/professores/7654321/disciplina/138/turmas/",
            [2112345, 9999999],
            format="json",
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "codigo_turma": "2112345",
                "data_disponibilizacao_aulas": None,
                "data_atribuicao_aula": "2024-02-01T00:00:00",
            }
        ]

    def test_lista_vazia_retorna_vazia(self, client, atribuicao):
        """Verifica lista vazia retorna vazia."""
        res = client.post(
            f"{_BASE}/professores/7654321/disciplina/138/turmas/",
            [],
            format="json",
        )
        assert res.status_code == 400

    def test_atribuicao_externa_sem_codigo_turma_direto_retorna_vazio(
        self,
        client,
        atribuicao_externa,
    ):
        """Verifica externo sem turma direta nao retorna periodo."""
        atribuicao_externa.codigo_turma_escola = None
        atribuicao_externa.codigo_serie_grade = 1040353
        atribuicao_externa.save(
            update_fields=["codigo_turma_escola", "codigo_serie_grade"]
        )

        res = client.post(
            f"{_BASE}/professores/98765432100/disciplina/138/turmas/",
            [2112345],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_codigo_turma_invalido_retorna_lista_vazia(
        self,
        client,
        atribuicao,
    ):
        """Verifica codigo_turma invalido retorna lista vazia."""
        res = client.post(
            f"{_BASE}/professores/7654321/disciplina/138/turmas/",
            ["string"],
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_payload_nao_lista_retorna_lista_vazia(self, client, atribuicao):
        """Verifica retorno vazio para entrada fora do formato esperado."""
        res = client.post(
            f"{_BASE}/professores/7654321/disciplina/138/turmas/",
            {"codigo_turma": 2112345},
            format="json",
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.post(
            f"{_BASE}/professores/7654321/disciplina/138/turmas/",
            [],
            format="json",
        )
        assert res.status_code == 403


class TestEP18AtribuicaoPeriodo:
    _URL = (
        f"{_BASE}/professores/7654321/turmas/2112345"
        "/componentes/138/atribuicao/periodo"
        "/inicio/2024-02-01/fim/2024-12-20/"
    )

    def test_atribuicao_dentro_do_periodo_retorna_true(
        self, client, atribuicao
    ):
        """Verifica atribuicao dentro do periodo retorna true."""
        res = client.post(self._URL, format="json")
        assert res.status_code == 200
        assert res.data is True

    def test_sem_atribuicao_retorna_false(self, client, db):
        """Verifica sem atribuicao retorna false."""
        res = client.post(self._URL, format="json")
        assert res.status_code == 200
        assert res.data is False

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.post(self._URL, format="json")
        assert res.status_code == 403


class TestEP19ProfessoresAtribuidosTurmaDisc:
    def test_retorna_professor_atribuido(self, client, atribuicao):
        """Verifica retorna professor atribuido."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data/"
            f"?data_ticks={_TICK_2024_02_02}"
        )
        assert res.status_code == 200
        assert any(p["codigo_rf"] == "7654321" for p in res.data)

    def test_retorna_externo_atribuido(self, client, atribuicao_externa):
        """Verifica retorna externo atribuido."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data/"
            f"?data_ticks={_TICK_2024_02_02}"
        )

        assert res.status_code == 200
        assert any(p["codigo_rf"] == "98765432100" for p in res.data)
        assert any(p["atribuicao_externa"] is True for p in res.data)

    def test_sem_atribuicao_retorna_vazio(self, client, db):
        """Verifica sem atribuicao retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data/"
            f"?data_ticks={_TICK_2024_02_02}"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_data_ticks_retorna_400(self, client):
        """Verifica validação de data em ticks obrigatória."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data/"
        )
        assert res.status_code == 400

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data/"
        )
        assert res.status_code == 403


class TestEP19bProfessoresAtribuidosTurmaDiscDataIso:
    def test_retorna_professor_atribuido(self, client, atribuicao):
        """Verifica retorna professor atribuido usando data ISO."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/"
            "atribuicao/data-iso/?data=2024-02-02"
        )
        assert res.status_code == 200
        assert any(p["codigo_rf"] == "7654321" for p in res.data)

    def test_retorna_externo_atribuido(self, client, atribuicao_externa):
        """Verifica retorna externo atribuido usando data ISO."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/"
            "atribuicao/data-iso/?data=2024-02-02"
        )

        assert res.status_code == 200
        assert any(p["codigo_rf"] == "98765432100" for p in res.data)
        assert any(p["atribuicao_externa"] is True for p in res.data)

    def test_sem_atribuicao_retorna_vazio(self, client, db):
        """Verifica sem atribuicao retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/"
            "atribuicao/data-iso/?data=2024-02-02"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_data_nao_filtra_vigencia(self, client, atribuicao):
        """Verifica que a ausência de data não bloqueia a consulta."""
        res = client.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data-iso/"
        )
        assert res.status_code == 200
        assert any(p["codigo_rf"] == "7654321" for p in res.data)

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/2112345/disciplinas/138/atribuicao/data-iso/"
        )
        assert res.status_code == 403


class TestEP20TitularPorTurmaDisciplina:
    def test_encontrado_retorna_200_com_rf(self, client, atribuicao):
        """Verifica payload do titular por turma e disciplina."""
        atribuicao.descricao_componente_curricular = "Matematica   "
        atribuicao.save(update_fields=["descricao_componente_curricular"])

        res = client.get(
            f"{_BASE}/professores/titular/turmas/2112345"
            "/componentes-curriculares/138/"
        )
        assert res.status_code == 200
        assert res.data == {
            "professor_rf": "7654321",
            "nome_professor": "Ana Silva",
            "disciplina": "Matematica",
            "disciplina_id": "138",
            "disciplinas_id": "138",
            "turma_id": 2112345,
        }

    def test_nao_encontrado_retorna_204(self, client, db):
        """Verifica ausência de professor."""
        res = client.get(
            f"{_BASE}/professores/titular/turmas/2112345"
            "/componentes-curriculares/138/"
        )
        assert res.status_code == 204

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(
            f"{_BASE}/professores/titular/turmas/2112345"
            "/componentes-curriculares/138/"
        )
        assert res.status_code == 403


class TestEP21TitularesPorTurmas:
    def test_turma_com_atribuicao_retorna_titular(self, client, atribuicao):
        """Verifica payload dos titulares das turmas."""
        atribuicao.descricao_componente_curricular = "Matematica   "
        atribuicao.save(update_fields=["descricao_componente_curricular"])

        res = client.get(
            f"{_BASE}/professores/titulares/?codigos_turmas=2112345"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "professor_rf": "7654321",
                "nome_professor": "Ana Silva",
                "disciplina": "Matematica",
                "disciplina_id": "138",
                "disciplinas_id": "138",
                "turma_id": 2112345,
            }
        ]

    def test_turma_sem_atribuicao_retorna_vazio(self, client, db):
        """Verifica turma sem atribuicao retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/titulares/?codigos_turmas=2112345"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_filtro_retorna_lista(self, client, atribuicao):
        """Verifica sem filtro retorna lista."""
        res = client.get(f"{_BASE}/professores/titulares/")
        assert res.status_code == 200
        assert isinstance(res.data, list)

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/titulares/")
        assert res.status_code == 403


class TestEP22TitularesPorTurma:
    def test_openapi_nao_documenta_data_referencia(self, anon):
        """Verifica remoção da data de referência do OpenAPI."""
        res = anon.get(
            f"{_BASE}/schema/",
            HTTP_ACCEPT="application/json",
        )

        assert res.status_code == 200
        endpoint = res.json()["paths"][
            "/api/v1/professores/{codigo_turma}/titulares/"
        ]["get"]
        assert {parameter["name"] for parameter in endpoint["parameters"]} == {
            "codigo_turma",
            "codigo_rf",
        }

    def test_retorna_atribuicoes(self, client, atribuicao_ano_corrente):
        """Verifica retorno das atribuições da turma."""
        res = client.get(f"{_BASE}/professores/2112345/titulares/")
        assert res.status_code == 200
        assert res.data == [
            {
                "professor_rf": "7654321",
                "nome_professor": "Ana Silva",
                "disciplina": "Matematica",
                "disciplina_id": 138,
                "disciplinas_id": "138",
                "turma_id": 2112345,
            }
        ]

    def test_rf_diferente_retorna_vazio(self, client, atribuicao_ano_corrente):
        """Verifica filtro opcional por RF."""
        res = client.get(
            f"{_BASE}/professores/2112345/titulares/?codigo_rf=0000000"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_retorna_atribuicao_externa(self, client, atribuicao_externa):
        """Verifica retorno de titular externo ativo no ano corrente."""
        atribuicao_externa.ano_atribuicao = date.today().year
        atribuicao_externa.save(update_fields=["ano_atribuicao"])

        res = client.get(f"{_BASE}/professores/2112345/titulares/")

        assert res.status_code == 200
        assert res.data == [
            {
                "professor_rf": "98765432100",
                "nome_professor": "João Ext",
                "disciplina": "Matematica",
                "disciplina_id": 138,
                "disciplinas_id": "138",
                "turma_id": 2112345,
            }
        ]

    def test_rota_antiga_nao_existe(self, client, atribuicao):
        """Verifica remoção da rota com parâmetro de agrupamento."""
        res = client.get(
            f"{_BASE}/professores/2112345/titulares"
            "/realizaAgrupamentoComponente/false/"
        )
        assert res.status_code == 404

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/2112345/titulares/")
        assert res.status_code == 403


class TestEP23TitularesPorUe:
    def test_openapi_documenta_contrato_do_endpoint(self, anon):
        """Verifica campos e parâmetros publicados no OpenAPI."""
        res = anon.get(
            f"{_BASE}/schema/",
            HTTP_ACCEPT="application/json",
        )

        assert res.status_code == 200
        schema = res.json()
        endpoint = schema["paths"][
            "/api/v1/professores/titulares/ue/"
            "{ue_codigo}/{data_referencia}/"
        ]["get"]
        response_items = endpoint["responses"]["200"]["content"][
            "application/json"
        ]["schema"]["items"]

        assert response_items == {
            "$ref": "#/components/schemas/TitularPorTurma"
        }
        assert {parameter["name"] for parameter in endpoint["parameters"]} == {
            "ue_codigo",
            "data_referencia",
        }
        assert set(
            schema["components"]["schemas"]["TitularPorTurma"]["properties"]
        ) == {
            "professor_rf",
            "nome_professor",
            "disciplina",
            "disciplina_id",
            "disciplinas_id",
            "turma_id",
        }

    def test_atribuicao_antes_da_data_retorna_titular(
        self, client, atribuicao
    ):
        """Verifica payload do titular da UE na data informada."""
        atribuicao.descricao_componente_curricular = "Matematica   "
        atribuicao.save(update_fields=["descricao_componente_curricular"])

        res = client.get(
            f"{_BASE}/professores/titulares/ue/000532/2024-06-01/"
        )
        assert res.status_code == 200
        assert res.data == [
            {
                "professor_rf": "7654321",
                "nome_professor": "Ana Silva",
                "disciplina": "Matematica",
                "disciplina_id": "138",
                "disciplinas_id": "138",
                "turma_id": 2112345,
            }
        ]

    def test_data_antes_da_atribuicao_retorna_vazio(self, client, atribuicao):
        """Verifica data antes da atribuicao retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/titulares/ue/000532/2024-01-31/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_atribuicao_retorna_vazio(self, client, db):
        """Verifica sem atribuicao retorna vazio."""
        res = client.get(
            f"{_BASE}/professores/titulares/ue/000532/2024-06-01/"
        )
        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/titulares/ue/000532/2024-06-01/")
        assert res.status_code == 403


class TestE01AdministradorSgpEscola:
    """Testes do endpoint de administradores."""

    @pytest.fixture
    def administradores(self, db):
        """Cria administradores de teste."""
        from apps.professores.models import AdministradorEscola

        AdministradorEscola.objects.create(
            codigo_ue="019251", rf_login="1234567"
        )
        AdministradorEscola.objects.create(
            codigo_ue="019251", rf_login="7654321"
        )
        AdministradorEscola.objects.create(
            codigo_ue="019252", rf_login="9999999"
        )

    def test_retorna_lista_de_rfs_da_escola(self, client, administradores):
        """Deve retornar lista de RFs da escola."""
        res = client.get(
            f"{_BASE}/professores/escolas/019251/administrador-sgp"
        )

        assert res.status_code == 200
        assert isinstance(res.data, list)
        assert len(res.data) == 2
        assert "1234567" in res.data
        assert "7654321" in res.data

    def test_retorna_lista_vazia_quando_sem_administradores(
        self, client, administradores
    ):
        """Deve retornar lista vazia quando escola não tem administradores."""
        res = client.get(
            f"{_BASE}/professores/escolas/999999/administrador-sgp"
        )

        assert res.status_code == 200
        assert res.data == []

    def test_aceita_codigo_ue_com_zeros_esquerda(
        self, client, administradores
    ):
        """Deve aceitar código UE com zeros à esquerda."""
        res = client.get(
            f"{_BASE}/professores/escolas/019251/administrador-sgp"
        )

        assert res.status_code == 200
        assert len(res.data) == 2

    def test_escola_sem_dados_retorna_vazio(self, client, db):
        """Deve retornar lista vazia quando não há dados sincronizados."""
        res = client.get(
            f"{_BASE}/professores/escolas/108500/administrador-sgp"
        )

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        """Verifica bloqueio sem API key."""
        res = anon.get(f"{_BASE}/professores/escolas/019251/administrador-sgp")
        assert res.status_code == 403


class TestBuscaUsuarioEol:
    """Teste a consulta dos dados pessoais e funcionais do servidor."""

    @pytest.fixture
    def usuario_eol(self):
        """Crie os registros funcionais utilizados nas consultas."""
        dados = {
            "codigo_servidor": 100,
            "codigo_rf": "0012345",
            "nome": "Ana Silva",
            "cpf": "00123456789",
            "cargo_base_id": 200,
            "codigo_cargo": 32,
            "cargo_valido": True,
            "unidade_valida": True,
            "tipo_escola": 1,
            "tipo_unidade": 1,
        }
        for origem, campos in [
            ("cargo_base", {}),
            ("lotacao", {}),
            ("laudo", {"tipo_laudo": "R"}),
            ("funcao_atividade", {"codigo_funcao": 15}),
            (
                "cargo_sobreposto",
                {
                    "cargo_sobreposto_id": 300,
                    "codigo_cargo": 337,
                    "tipo_escola": 2,
                },
            ),
            ("cargo_base", {"cargo_base_id": 201}),
            (
                "cargo_base",
                {
                    "codigo_servidor": 101,
                    "codigo_rf": "0012346",
                    "cpf": "00123456780",
                    "cargo_base_id": 202,
                },
            ),
        ]:
            ServidorVinculo.objects.create(origem=origem, **(dados | campos))
        AtribuicaoAula.objects.create(
            cargo_base_id=200,
            codigo_componente_curricular=138,
            ano_atribuicao=timezone.localdate().year,
            data_atribuicao_origem=timezone.make_aware(
                datetime(2026, 2, 1, 8, 30, 0, 123000),
            ),
        )

    @pytest.mark.parametrize(
        "identificador",
        [
            {"codigo_servidor": 100},
            {"codigo_rf": "0012345"},
            {"cpf": "00123456789"},
        ],
    )
    def test_retorna_usuario(self, client, usuario_eol, identificador):
        """Verifique os dados retornados pelo identificador informado."""
        res = client.get(_URL_USUARIO_EOL, identificador)

        assert res.status_code == 200

        dados = res.data

        assert dados["CodigoServidor"] == 100
        assert dados["CodigoRf"] == "0012345"
        assert dados["Nome"] == "Ana Silva"
        assert dados["Cpf"] == "00123456789"
        assert dados["TipoLaudo"] == "R"
        assert dados["EhProfessorReadaptado"] is True
        assert dados["PossuiAfastamentoDefinitivo"] is False
        assert dados["PossuiLaudoAtivo"] is True
        assert dados["LaudoEhValido"] is True
        assert dados["EhProfessorSgp"] is True
        assert dados["EhProfessorEmei"] is True
        assert dados["PossuiCargoEmEmei"] is False
        assert dados["PossuiCargoSobrePostoEmEmei"] is True
        assert dados["DataCessasaoLaudo"] is None
        assert dados["FuncoesAtividade"] == []
        assert dados["FuncoesExternas"] == []
        assert "Senha" not in dados

        assert len(dados["Cargos"]) == 2
        assert len(dados["CargosSobrePosto"]) == 1

        cargo = dados["Cargos"][0]

        assert cargo["Id"] == 200
        assert cargo["Codigo"] == 32
        assert cargo["TipoEscola"] == 1
        assert cargo["TipoUnidadeEducacao"] == 1
        assert cargo["CodigoComponenteCurricular"] == 138
        assert cargo["CodigoCargoSobrePostoReferencia"] == 337
        assert cargo["PossuiCargoSobrePosto"] is True
        assert cargo["PossuiFuncaoAtividade"] is True
        assert cargo["EhCargoSgp"] is True
        assert cargo["EhCargoEmei"] is False
        assert cargo["DataAtribuicao"] == "2026-02-01T08:30:00.123"

        funcao = cargo["FuncaoAtividade"]

        assert funcao["Codigo"] == 15
        assert funcao["TipoEscola"] == 1
        assert funcao["TipoUnidadeEducacao"] == 1

        sobreposto = dados["CargosSobrePosto"][0]

        assert sobreposto["Id"] == 300
        assert sobreposto["Codigo"] == 337
        assert sobreposto["EhCargoEmei"] is True
        assert sobreposto["EhCargoSgp"] is False
        assert sobreposto["PossuiCargoSobrePosto"] is False
        assert sobreposto["FuncaoAtividade"] is None

        segundo_cargo = dados["Cargos"][1]

        assert segundo_cargo["Id"] == 201
        assert segundo_cargo["CodigoComponenteCurricular"] == 0
        assert segundo_cargo["FuncaoAtividade"] is None
        assert segundo_cargo["DataAtribuicao"] is None

    @pytest.mark.parametrize(
        "identificadores",
        [
            {},
            {"codigo_servidor": -1},
            {"codigo_servidor": "invalido"},
            {"codigo_servidor": 2147483648},
            {"codigo_rf": ""},
            {"codigo_rf": "12345678"},
            {"cpf": ""},
            {"cpf": "123"},
            {"cpf": "abcdefghijk"},
            {"cpf": "123.456.789-00"},
            {"codigo_servidor": 100, "codigo_rf": "0012345"},
            {"codigo_servidor": 100, "cpf": "00123456789"},
            {"codigo_rf": "0012345", "cpf": "00123456789"},
            {
                "codigo_servidor": 100,
                "codigo_rf": "0012345",
                "cpf": "00123456789",
            },
        ],
    )
    def test_identificadores_invalidos(self, client, identificadores):
        """Verifique a rejeição dos identificadores inválidos."""
        res = client.get(_URL_USUARIO_EOL, identificadores)

        assert res.status_code == 400

    @pytest.mark.parametrize(
        "parametro",
        [
            "cargo_id",
            "codigo_componente_curricular",
            "codigo_funcao_atividade",
        ],
    )
    def test_parametros_invalidos(self, client, parametro):
        """Verifique a rejeição dos parâmetros não suportados."""
        res = client.get(
            _URL_USUARIO_EOL,
            {
                "codigo_servidor": 100,
                parametro: 200,
            },
        )

        assert res.status_code == 400

    @pytest.mark.parametrize(
        "identificador",
        [
            {"codigo_servidor": 999},
            {"codigo_rf": "9999999"},
            {"cpf": "99999999999"},
        ],
    )
    def test_sem_resultado(self, client, identificador):
        """Verifique a resposta sem registros correspondentes."""
        res = client.get(_URL_USUARIO_EOL, identificador)

        assert res.status_code == 204

    def test_codigo_servidor_zero(self, client):
        """Verifique a resposta para o código de servidor zero."""
        res = client.get(
            _URL_USUARIO_EOL,
            {"codigo_servidor": 0},
        )

        assert res.status_code == 200

        dados = res.data

        assert dados["CodigoServidor"] == 0
        assert dados["CodigoRf"] is None
        assert dados["Cargos"] == []
        assert dados["CargosSobrePosto"] == []
        assert dados["PossuiLaudoAtivo"] is False

    def test_usuario_sem_cargos_validos(self, client):
        ServidorVinculo.objects.create(
            codigo_servidor=100,
            codigo_rf="0012345",
            cargo_base_id=0,
            origem="cargo_base",
            codigo_cargo=32,
            cargo_valido=True,
            unidade_valida=False,
            nome="Ana",
        )

        res = client.get(
            _URL_USUARIO_EOL,
            {"codigo_servidor": 100},
        )

        assert res.status_code == 200
        assert res.data["Cargos"] == []
        assert res.data["CargosSobrePosto"] == []
        assert res.data["PossuiLaudoAtivo"] is False

    def test_cpf_com_multiplos_vinculos(self, client, usuario_eol):
        """Verifique a rejeição de identificações funcionais distintas."""
        ServidorVinculo.objects.create(
            codigo_servidor=102,
            codigo_rf="0012347",
            cpf="00123456789",
            cargo_base_id=300,
            origem="cargo_base",
            codigo_cargo=32,
            cargo_valido=True,
            unidade_valida=False,
            nome="Ana",
        )

        res = client.get(
            _URL_USUARIO_EOL,
            {"cpf": "00123456789"},
        )

        assert res.status_code == 409

    def test_sem_api_key_retorna_403(self, anon, settings):
        """Verifique o bloqueio de requisições sem API key."""
        settings.API_KEY = "test-key"

        res = anon.get(
            _URL_USUARIO_EOL,
            {"codigo_servidor": 100},
        )

        assert res.status_code == 403
