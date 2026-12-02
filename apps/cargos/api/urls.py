"""Rotas da API do domínio de cargos."""

from django.urls import path

from apps.cargos.api.views import CargosView, TiposConcursoView

urlpatterns = [
    path("professores/cargos/", CargosView.as_view(), name="cargos-listar"),
    path(
        "professores/cargos/concurso/tipos/",
        TiposConcursoView.as_view(),
        name="concurso-tipos",
    ),
]
