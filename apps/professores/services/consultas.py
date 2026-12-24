"""Contratos e consultas de professores por escola e identificação."""

from typing import Any

from django.db.models import QuerySet

from apps.professores import repositories
from apps.professores.models import (
    ContratoExterno,
)


def obter_contratos_externos(
    cpf: str, codigos_funcoes_externas: list[int] | None
) -> QuerySet[ContratoExterno]:
    """Retorna contratos externos para o CPF e as funções informadas.

    Args:
        cpf: CPF da pessoa, com 11 dígitos sem pontuação.
        codigos_funcoes_externas: Funções solicitadas ou todas se nulo.

    Returns:
        QuerySet de contratos sem motivo de desligamento.
    """
    return repositories.obter_contratos_externos(cpf, codigos_funcoes_externas)


def buscar_professores_escola(
    codigo_eol_escola: str,
    ano_letivo: int = 0,
) -> list[dict]:
    """Lista professores de uma escola.

    Args:
        codigo_eol_escola: Código EOL da escola consultada.
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.buscar_professores_escola(
        codigo_eol_escola,
        ano_letivo,
    )


def obter_nome_rf(rf_professor: str) -> str | None:
    """Retorna nome do professor por registro funcional.

    Args:
        rf_professor: Registro funcional do professor consultado.

    Returns:
        Texto encontrado ou ``None`` quando não houver resultado.
    """
    return repositories.obter_nome_rf(rf_professor)


def buscar_professor_com_atribuicao_aula_ano_letivo(
    codigo_rf: str, ano_letivo: int
) -> dict | None:
    """Retorna dados do professor com atribuicao de aula no ano letivo.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.

    Returns:
        Dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.buscar_professor_com_atribuicao_aula_ano_letivo(
        codigo_rf, ano_letivo
    )


def buscar_por_rf_dre_ue(
    codigo_rf: str,
    ano_letivo: int,
    ue_id: str | None = None,
    buscar_outros_cargos: bool = False,
) -> dict | None:
    """Retorna dados do professor por RF/ano, com escopo e fallback externo.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.
        ue_id: Código opcional da unidade educacional usada como escopo.
        buscar_outros_cargos: Indica se a busca deve ignorar o escopo de cargo.

    Returns:
        Dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.buscar_por_rf_dre_ue(
        codigo_rf,
        ano_letivo,
        ue_id=ue_id,
        buscar_outros_cargos=buscar_outros_cargos,
    )


def buscar_professor_por_rf(
    codigo_rf: str,
    ano_letivo: int,
    dre_id: str | None = None,
    ue_id: str | None = None,
    buscar_outros_cargos: bool = False,
    tipo_busca: str | None = None,
) -> dict | None:
    """Seleciona a consulta de professor pelos filtros informados.

    Args:
        codigo_rf: Registro funcional ou CPF recebido na consulta.
        ano_letivo: Ano letivo de referência.
        dre_id: DRE recebida no contrato atual, usada para selecionar a busca.
        ue_id: UE opcional da consulta com localização.
        buscar_outros_cargos: Filtro interpretado pela consulta selecionada.
        tipo_busca: ``rf`` ou ``rf_dre_ue``; omitido, usa a localização.

    Returns:
        Dados da consulta original ou ``None`` quando não encontrados.
    """
    if tipo_busca is None:
        tipo_busca = "rf_dre_ue" if dre_id or ue_id else "rf"
    if tipo_busca == "rf":
        return buscar_professor_com_atribuicao_aula_ano_letivo(
            codigo_rf, ano_letivo
        )
    return buscar_por_rf_dre_ue(
        codigo_rf,
        ano_letivo,
        ue_id=ue_id,
        buscar_outros_cargos=buscar_outros_cargos,
    )


def autocomplete_professores(
    ano_letivo: int,
    ue_id: str | None = None,
    nome: str | None = None,
) -> list[dict]:
    """Lista professores para autocomplete.

    Args:
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.
        ue_id: Código opcional da unidade educacional usada como escopo.
        nome: Trecho do nome usado no autocomplete.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.autocomplete_professores(
        ano_letivo,
        ue_id=ue_id,
        nome=nome,
    )


def buscar_por_lista_rf(ano_letivo: int, dados: Any) -> list[dict]:
    """Lista professores por registros funcionais.

    Args:
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.
        dados: Lista de registros funcionais recebida no corpo.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    lista_rf = dados if isinstance(dados, list) else []
    return repositories.buscar_por_lista_rf(ano_letivo, lista_rf)
