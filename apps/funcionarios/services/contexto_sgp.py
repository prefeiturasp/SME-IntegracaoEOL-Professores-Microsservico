"""Contexto funcional do SGP e da Sondagem."""

from typing import Any

from django.utils import timezone

from apps.professores import services as professores


def contexto_funcional_sgp(
    login: str, cd_funcao_externa: list[int] | None = None
) -> dict[str, Any]:
    """Reúne os dados funcionais e educacionais do SGP e da Sondagem.

    Args:
        login: RF do servidor ou CPF do funcionário externo.
        cd_funcao_externa: Funções externas aceitas para o CPF.

    Returns:
        Cadastros e dados educacionais por RF ou contratos por CPF.

    Raises:
        ValueError: Se o RF identificar mais de um servidor.
    """
    contexto: dict[str, Any] = {
        "usuario_atual": None,
        "usuario_historico": None,
        "turmas_atribuidas": [],
        "etapas_ensino": [],
        "turmas_disponibilizadas": [],
        "contratos_externos": [],
    }
    if len(login) == 11:
        contexto["contratos_externos"] = professores.obter_contratos_externos(
            login, cd_funcao_externa
        )
        return contexto

    atual, historico = professores.buscar_cadastros_por_rf(login)
    contexto.update(
        usuario_atual=atual,
        usuario_historico=historico,
        turmas_atribuidas=professores.buscar_turmas_atribuidas_servidor(login),
        etapas_ensino=professores.buscar_etapas_ensino_servidor(
            login, timezone.localdate().year
        ),
        turmas_disponibilizadas=(
            professores.buscar_turmas_disponibilizadas_servidor(login)
        ),
    )
    return contexto
