"""Testes das views do domínio de cargos."""

from datetime import date

import pytest

from apps.cargos.models import Cargo, CargoConcurso

pytestmark = pytest.mark.django_db

_BASE = "/api/v1/professores"
_TIPOS_CONCURSO = f"{_BASE}/cargos/concurso/tipos/"


class TestCargosView:
    def test_retorna_cargos_ativos(self, client):
        Cargo.objects.create(codigo_cargo=3360, nome_cargo="DIRETOR")
        Cargo.objects.create(
            codigo_cargo=9999,
            nome_cargo="CANCELADO",
            dt_cancelamento=date(2024, 1, 1),
        )

        res = client.get(f"{_BASE}/cargos/")

        assert res.status_code == 200
        assert res.data == [
            {"codigo_cargo": 3360, "nome_cargo": "DIRETOR"},
        ]

    def test_sem_cargos_retorna_lista_vazia(self, client):
        res = client.get(f"{_BASE}/cargos/")

        assert res.status_code == 200
        assert res.data == []

    def test_sem_api_key_retorna_403(self, anon):
        res = anon.get(f"{_BASE}/cargos/")

        assert res.status_code == 403


class TestTiposConcursoView:
    """Testes da listagem de tipos de concurso."""

    def test_agrupa_codigos_de_cargo_por_tipo_de_concurso(self, client):
        """Retorna um item por tipo com os códigos de cargo sem duplicados."""
        CargoConcurso.objects.bulk_create(
            [
                CargoConcurso(
                    codigo=1,
                    descricao="Docente",
                    numero_processo=123,
                    cargo=20,
                ),
                CargoConcurso(
                    codigo=1,
                    descricao="Docente",
                    numero_processo=123,
                    cargo=10,
                ),
                CargoConcurso(
                    codigo=1,
                    descricao="Docente",
                    numero_processo=123,
                    cargo=10,
                ),
                CargoConcurso(
                    codigo=2, descricao=None, numero_processo=456, cargo=30
                ),
            ]
        )

        res = client.get(_TIPOS_CONCURSO)

        assert res.status_code == 200
        assert res.json() == [
            {
                "codigo": "1",
                "descricao": "Docente",
                "numero_processo": "123",
                "cargos": [10, 20],
            },
            {
                "codigo": "2",
                "descricao": "",
                "numero_processo": "456",
                "cargos": [30],
            },
        ]

    def test_sem_concursos_retorna_lista_vazia(self, client):
        """Retorna lista vazia quando a tabela está vazia."""
        res = client.get(_TIPOS_CONCURSO)

        assert res.status_code == 200
        assert res.json() == []

    def test_sem_api_key_retorna_403(self, anon):
        """Exige a mesma autenticação das demais rotas."""
        res = anon.get(_TIPOS_CONCURSO)

        assert res.status_code == 403

    def test_openapi_documenta_tag_cargos(self, anon):
        """Publica a rota com a tag Cargos no schema do Swagger."""
        res = anon.get("/api/v1/schema/", HTTP_ACCEPT="application/json")

        assert res.status_code == 200
        assert res.json()["paths"][_TIPOS_CONCURSO]["get"]["tags"] == ["Cargos"]
