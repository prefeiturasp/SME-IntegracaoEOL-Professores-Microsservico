"""Contratos e funções de funcionários externos."""

from typing import Any

from apps.funcionarios import repositories


def funcionarios_por_funcao_externa(
    codigo_ue: str,
    codigo_funcao_externa: int | None = None,
) -> list[dict]:
    """Lista funcionarios externos de uma unidade por funcao.

    Args:
        codigo_ue: Código EOL da unidade educacional consultada.
        codigo_funcao_externa: Código da função externa usada no filtro.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.funcionarios_por_funcao_externa(
        codigo_ue,
        codigo_funcao_externa or 0,
    )


def funcionarios_por_lista_funcoes_externas(
    ue_codigo: str,
    funcoes_param: list[str],
) -> list[dict]:
    """Lista funcionarios externos de uma unidade por funcoes.

    Args:
        ue_codigo: Código EOL da unidade educacional consultada.
        funcoes_param: Códigos de funções recebidos como texto pela API.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    funcoes = [int(funcao) for funcao in funcoes_param]
    return repositories.funcionarios_por_lista_funcoes_externas(
        ue_codigo,
        funcoes,
    )


def buscar_resumo_por_cpf(cpf: str) -> list[dict[str, Any]]:
    """Obtém o resumo cadastral de um funcionário externo.

    Args:
        cpf: CPF com 11 dígitos, sem pontuação.

    Returns:
        Vínculos distintos ou uma lista vazia quando não há contratos.
    """
    return repositories.buscar_resumo_por_cpf(cpf)


def funcionario_externo_por_cpf(cpf: str) -> list[dict] | None:
    """Retorna funcionario externo por CPF.

    Args:
        cpf: CPF do funcionário externo consultado.

    Returns:
        Lista de dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.funcionario_externo_por_cpf(cpf)


def nome_cpf_servidor(registro_funcional: str) -> dict | None:
    """Retorna nome e CPF do servidor por registro funcional.

    Args:
        registro_funcional: Registro funcional do servidor consultado.

    Returns:
        Dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.nome_cpf_servidor(registro_funcional)
