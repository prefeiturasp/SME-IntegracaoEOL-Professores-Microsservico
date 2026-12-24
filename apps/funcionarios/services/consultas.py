"""Consultas de funcionários e suas unidades de exercício."""

from typing import Any

from apps.funcionarios import repositories


def funcionarios_por_ue(
    codigo_ue: str,
    filtros: dict[str, Any],
) -> list[dict]:
    """Lista funcionarios de uma unidade educacional.

    Args:
        codigo_ue: Código EOL da unidade educacional consultada.
        filtros: Filtros opcionais aplicados à consulta de funcionários.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.funcionarios_por_ue(codigo_ue, filtros=filtros)


def funcionarios_ue(
    codigo_ue: str,
    filtros: dict[str, Any],
    codigos_rfs: list[str] | None = None,
    filtro: str | None = None,
) -> list[dict]:
    """Lista funcionários ativos de uma unidade educacional.

    Args:
        codigo_ue: Código EOL da unidade educacional consultada.
        filtros: Filtros opcionais aplicados à consulta.
        codigos_rfs: Registros funcionais usados na busca direta.
        filtro: Texto usado na busca por nome ou RF.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.funcionarios_por_ue(
        codigo_ue,
        filtros=filtros,
        somente_professores=False,
        codigos_rfs=codigos_rfs,
        filtro=filtro,
    )


def funcionarios_por_cargo(codigo_cargo: int) -> list[dict]:
    """Lista funcionários ativos por cargo.

    Args:
        codigo_cargo: Código do cargo consultado.

    Returns:
        Lista de dados encontrados para o cargo informado.
    """
    return repositories.funcionarios_por_cargo(codigo_cargo)


def supervisores_por_dre(
    codigo_dre: str,
    codigos_rfs: list[str],
) -> list[dict]:
    """Lista supervisores vinculados à DRE.

    Args:
        codigo_dre: Código EOL da DRE consultada.
        codigos_rfs: Registros funcionais considerados na busca.

    Returns:
        Lista de supervisores encontrados.
    """
    return repositories.supervisores_por_dre(codigo_dre, codigos_rfs)


def supervisores_dres(codigo_dre: str) -> list[dict]:
    """Lista supervisores da DRE.

    Args:
        codigo_dre: Codigo EOL da DRE consultada.

    Returns:
        Lista de supervisores encontrados.
    """
    return repositories.supervisores_dres(codigo_dre)


def funcionarios_por_lista_cargos(
    ue_codigo: str,
    cargos_param: list[str],
) -> list[dict]:
    """Lista funcionarios de uma unidade por cargos.

    Args:
        ue_codigo: Código EOL da unidade educacional consultada.
        cargos_param: Códigos de cargos recebidos como texto pela API.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    cargos = [int(cargo) for cargo in cargos_param]
    if cargos:
        return repositories.funcionarios_por_lista_cargos(ue_codigo, cargos)
    return repositories.funcionarios_por_ue(ue_codigo)


def funcionarios_por_funcao_atividade(
    codigo_ue: str,
    codigo_funcao_atividade: int | None = None,
) -> list[dict]:
    """Lista funcionarios de uma unidade por funcao de atividade.

    Args:
        codigo_ue: Código EOL da unidade educacional consultada.
        codigo_funcao_atividade: Código da função de atividade usada no filtro.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.funcionarios_por_funcao_atividade(
        codigo_ue,
        codigo_funcao_atividade or 0,
    )


def funcionarios_por_lista_funcoes_atividade(
    ue_codigo: str,
    funcoes_param: list[str],
) -> list[dict]:
    """Lista funcionarios por funcoes de atividade.

    Args:
        ue_codigo: Código EOL da unidade educacional consultada.
        funcoes_param: Códigos de funções recebidos como texto pela API.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    funcoes = [int(funcao) for funcao in funcoes_param]
    return repositories.funcionarios_por_lista_funcoes_atividade(
        ue_codigo,
        funcoes,
    )


def cargos_funcionario(registro_funcional: str) -> Any:
    """Lista cargos do funcionario por registro funcional.

    Args:
        registro_funcional: Registro funcional do servidor consultado.

    Returns:
        Vínculos funcionais encontrados.
    """
    return repositories.cargos_funcionario(registro_funcional)


def nome_servidor(registro_funcional: str) -> str | None:
    """Retorna nome usuario EOL do servidor.

    Args:
        registro_funcional: Registro funcional do servidor consultado.

    Returns:
        Texto encontrado ou ``None`` quando não houver resultado.
    """
    return repositories.nome_servidor(registro_funcional)


def servidor_ativo(registro_funcional: str) -> bool:
    """Verifica se o servidor esta ativo.

    Args:
        registro_funcional: Registro funcional do servidor consultado.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.servidor_ativo(registro_funcional)


def dre_ue_cargo(
    registro_funcional: str,
    codigo_cargo: int,
) -> list[dict] | None:
    """Retorna unidade do funcionario por cargo.

    Args:
        registro_funcional: Registro funcional do servidor consultado.
        codigo_cargo: Código do cargo usado para filtrar atribuições.

    Returns:
        Lista de dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.dre_ue_cargo(registro_funcional, codigo_cargo)


def buscar_por_lista_rf(payload: Any) -> list[dict]:
    """Lista resumos de funcionarios por registros funcionais.

    Args:
        payload: Lista de registros funcionais recebida no corpo.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    lista = payload if isinstance(payload, list) else []
    return repositories.buscar_por_lista_rf_func(lista)


def buscar_por_lista_login(payload: Any) -> list[dict]:
    """Lista resumos de funcionarios por logins.

    Args:
        payload: Lista de logins recebida no corpo.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    lista = payload if isinstance(payload, list) else []
    return repositories.buscar_por_lista_login(lista)


def buscar_funcionarios(payload: Any) -> list[dict]:
    """Lista funcionários por filtros básicos.

    Args:
        payload: Filtros de RF, UE e nome recebidos no corpo.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    filtros = payload if isinstance(payload, dict) else {}
    return repositories.buscar_funcionarios(
        codigo_rf=filtros.get("codigo_rf"),
        codigo_ue=filtros.get("codigo_ue"),
        nome_servidor=filtros.get("nome_servidor"),
    )
