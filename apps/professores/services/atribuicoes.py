"""Validade, períodos e situação das atribuições."""

from dataclasses import dataclass
from datetime import date
from typing import Any

from apps.professores import repositories


@dataclass(frozen=True)
class ResultadoServico:
    """Representa o resultado produzido pela camada de serviço."""

    payload: Any
    status_code: int = 200


def verificar_validade(codigo_rf: str) -> bool:
    """Verifica se o professor possui vinculo valido.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.verificar_validade(codigo_rf)


def unidades_com_atribuicao_valida(codigo_rf: str) -> list[str]:
    """Lista UEs com atribuicao valida do professor (base do recorte EMEI).

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.

    Returns:
        Lista de códigos encontrados para os filtros informados.
    """
    return repositories.unidades_com_atribuicao_valida(codigo_rf)


def atribuicao_status(codigo_rf: str, codigo_turma: int) -> dict:
    """Retorna status de atribuicao do professor na turma.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.

    Returns:
        Dados do status de atribuição mais recente na turma.
    """
    return repositories.atribuicao_status(codigo_rf, codigo_turma)


def _data_iso_ou_none(data_str: str | None) -> date | None:
    """Retorna data opcional a partir de texto ISO.

    Args:
        data_str: Data em formato ISO recebida pela API.

    Returns:
        Data convertida, ou ``None`` quando não informada.
    """
    if not data_str:
        return None
    return date.fromisoformat(data_str)


def atribuicao_verificar_data(
    codigo_rf: str,
    codigo_turma: int,
    data_consulta: str | None,
) -> bool:
    """Verifica atribuicao do professor na turma em uma data.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        data_consulta: Data opcional usada para validar vigência.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.atribuicao_verificar_data(
        codigo_rf,
        codigo_turma,
        _data_iso_ou_none(data_consulta),
    )


def atribuicao_disciplina_data(
    codigo_rf: str,
    codigo_turma: int,
    disciplina_id: int,
    data_consulta: str | None,
) -> bool:
    """Verifica atribuicao do professor na disciplina em uma data.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        disciplina_id: Identificador do componente curricular ou disciplina.
        data_consulta: Data opcional usada para validar vigência.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.atribuicao_disciplina_data(
        codigo_rf,
        codigo_turma,
        disciplina_id,
        _data_iso_ou_none(data_consulta),
    )


def atribuicao_disciplina_datatick(
    codigo_rf: str,
    codigo_turma: int,
    disciplina_id: int,
    data_consulta_tick: str | None,
) -> ResultadoServico:
    """Verifica atribuicao do professor usando data em ticks.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        disciplina_id: Identificador do componente curricular ou disciplina.
        data_consulta_tick: Data em ticks usada para validar vigência.

    Returns:
        Resultado do serviço com payload e status HTTP.
    """
    if not data_consulta_tick:
        return ResultadoServico(
            {"detail": "Deve ser informada uma data valida"},
            400,
        )
    return ResultadoServico(
        repositories.atribuicao_disciplina_datatick(
            codigo_rf,
            codigo_turma,
            disciplina_id,
            int(data_consulta_tick),
        )
    )


def atribuicao_recorrencia_datas(
    codigo_rf: str,
    codigo_turma: int,
    disciplina_id: int,
    data_ticks: list[str],
) -> ResultadoServico:
    """Lista resultados de atribuicao para datas recorrentes.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        disciplina_id: Identificador do componente curricular ou disciplina.
        data_ticks: Datas em ticks usadas para validar vigência.

    Returns:
        Resultado do serviço com payload e status HTTP.
    """
    ticks = [int(tick) for tick in data_ticks]
    if not ticks:
        return ResultadoServico(
            {"detail": "\u00c9 necess\u00e1rio informar as datas em ticks!"},
            400,
        )
    return ResultadoServico(
        repositories.atribuicao_recorrencia_datas(
            codigo_rf,
            codigo_turma,
            disciplina_id,
            ticks,
        )
    )


def atribuicao_turmas_lista(
    codigo_rf: str,
    disciplina_id: int,
    payload: Any,
) -> ResultadoServico:
    """Lista resultados de atribuicao em turmas por disciplina.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        disciplina_id: Identificador do componente curricular ou disciplina.
        payload: Lista de códigos de turma recebida no corpo.

    Returns:
        Resultado do serviço com payload e status HTTP.
    """
    if not payload:
        return ResultadoServico({"detail": "Informe uma turma!"}, 400)
    if not isinstance(payload, list):
        return ResultadoServico([])
    try:
        codigos_turma = [int(codigo) for codigo in payload]
    except (TypeError, ValueError):
        return ResultadoServico([])
    return ResultadoServico(
        repositories.atribuicao_turmas_lista(
            codigo_rf,
            disciplina_id,
            codigos_turma,
        )
    )


def atribuicao_periodo(
    codigo_rf: str,
    codigo_turma: int,
    componente_curricular_id: int,
    data_inicio_periodo: str,
    data_fim_periodo: str,
) -> bool:
    """Verifica atribuicao do professor em periodo.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        componente_curricular_id: ID do componente curricular consultado.
        data_inicio_periodo: Data inicial do período consultado.
        data_fim_periodo: Data final do período consultado.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.atribuicao_periodo(
        codigo_rf,
        codigo_turma,
        componente_curricular_id,
        date.fromisoformat(data_inicio_periodo),
        date.fromisoformat(data_fim_periodo),
    )


def professores_atribuidos_turma_disc(
    codigo_turma: int,
    disciplina_id: int,
    data_ticks: str | None,
) -> ResultadoServico:
    """Lista professores atribuidos a turma e disciplina em data.

    Args:
        codigo_turma: Código EOL da turma consultada.
        disciplina_id: Identificador do componente curricular ou disciplina.
        data_ticks: Datas em ticks usadas para validar vigência.

    Returns:
        Resultado do serviço com payload e status HTTP.
    """
    if not data_ticks:
        return ResultadoServico(
            {"detail": "Deve ser informada uma data v\u00e1lida"},
            400,
        )
    return ResultadoServico(
        repositories.professores_atribuidos_turma_disc(
            codigo_turma,
            disciplina_id,
            int(data_ticks),
        )
    )


def professores_atribuidos_turma_disc_data(
    codigo_turma: int,
    disciplina_id: int,
    data: str | None,
) -> list[dict]:
    """Lista professores atribuidos a turma e disciplina em data ISO.

    Args:
        codigo_turma: Código EOL da turma consultada.
        disciplina_id: Identificador do componente curricular ou disciplina.
        data: Data opcional em formato ISO usada para validar vigência.

    Returns:
        Lista de professores efetivos e externos atribuídos.
    """
    return repositories.professores_atribuidos_turma_disc_data(
        codigo_turma,
        disciplina_id,
        _data_iso_ou_none(data),
    )
