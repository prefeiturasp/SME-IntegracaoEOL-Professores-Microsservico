"""Turmas, etapas e titularidade docente."""

from datetime import date, datetime

from django.db.models import QuerySet

from apps.professores import repositories
from apps.professores.models import (
    AtribuicaoAula,
)


def buscar_turmas_professor_escola_ano(
    codigo_eol_escola: str,
    ano_letivo: int,
    codigo_rf: str | None = None,
) -> list[dict]:
    """Lista turmas atribuidas em escola e ano letivo.

    Args:
        codigo_eol_escola: Código EOL da escola consultada.
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.
        codigo_rf: Registro funcional do professor ou servidor consultado.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.buscar_turmas_professor_escola_ano(
        codigo_rf or "",
        codigo_eol_escola,
        ano_letivo,
    )


def buscar_turmas_professor(
    codigo_rf: str,
    ano_letivo: int | None = None,
) -> list[dict]:
    """Lista turmas atribuidas ao professor.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        ano_letivo: Ano letivo usado para filtrar vínculos e atribuições.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    if ano_letivo is not None:
        return repositories.buscar_turmas_professor_ano(codigo_rf, ano_letivo)
    return repositories.buscar_turmas_professor(codigo_rf)


def buscar_turmas_professor_todos_anos(codigo_rf: str) -> list[dict]:
    """Lista turmas atribuídas ao professor sem filtro de ano letivo.

    Args:
        codigo_rf: Registro funcional ou CPF do professor.

    Returns:
        Atribuições de turma de todos os anos letivos.
    """
    return repositories.buscar_turmas_professor_todos_anos(codigo_rf)


def buscar_abrangencia_funcionario_perfil(
    login: str,
    id_perfil: str,
) -> dict:
    """Lista abrangência de turmas do funcionário.

    Args:
        login: Login do funcionário usado na consulta.
        id_perfil: Identificador do perfil SGP usado na consulta.

    Returns:
        Abrangência organizada por DRE, UE e turma.
    """
    return repositories.buscar_abrangencia_funcionario_perfil(login, id_perfil)


def turmas_atribuidas_ue(
    codigo_rf: str,
    cargos: list[int] | None = None,
    codigo_dre: str | None = None,
) -> list[dict]:
    """Lista turmas atribuídas por vínculo com UE.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        cargos: Códigos de cargos usados como filtro.
        codigo_dre: Código EOL da DRE usada na consulta.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.turmas_atribuidas_ue(codigo_rf, cargos, codigo_dre)


def disciplinas_turmas_atribuidas_ue(
    codigo_rf: str,
    codigo_turma: int,
    cargos: list[int] | None = None,
    codigo_dre: str | None = None,
) -> list[dict]:
    """Lista disciplinas atribuídas por vínculo com UE.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.
        codigo_turma: Código EOL da turma consultada.
        cargos: Códigos de cargos usados como filtro.
        codigo_dre: Código EOL da DRE usada na consulta.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.disciplinas_turmas_atribuidas_ue(
        codigo_rf,
        codigo_turma,
        cargos,
        codigo_dre,
    )


def titular_por_turma_disciplina(
    codigo_turma: int,
    codigo_componente_curricular: int,
) -> dict | None:
    """Retorna professor titular por turma e disciplina.

    Args:
        codigo_turma: Código EOL da turma consultada.
        codigo_componente_curricular: Código do componente curricular.

    Returns:
        Dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.titular_por_turma_disciplina(
        codigo_turma,
        codigo_componente_curricular,
    )


def titulares_por_turmas(codigos_turmas: list[str]) -> list[dict]:
    """Lista professores titulares por turmas.

    Args:
        codigos_turmas: Códigos EOL das turmas consultadas.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    codigos = [int(codigo) for codigo in codigos_turmas]
    return repositories.titulares_por_turmas(codigos)


def titulares_por_turma(
    codigo_turma: int,
    codigo_rf: str | None = None,
) -> list[dict]:
    """Lista professores titulares por turma.

    Args:
        codigo_turma: Código EOL da turma consultada.
        codigo_rf: Registro funcional do professor ou servidor consultado.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.titulares_por_turma(
        codigo_turma,
        codigo_rf=codigo_rf,
    )


def titulares_por_ue(
    ue_codigo: str,
    data_referencia: str,
) -> list[dict]:
    """Lista professores titulares por unidade e data de referencia.

    Args:
        ue_codigo: Código EOL da unidade educacional consultada.
        data_referencia: Data de referência usada para validar vigência.

    Returns:
        Lista de dados encontrados para os filtros informados.
    """
    return repositories.titulares_por_ue(
        ue_codigo,
        date.fromisoformat(data_referencia),
    )


def buscar_etapas_ensino_servidor(
    codigo_rf: str, ano_atribuicao: int | None = None
) -> QuerySet[AtribuicaoAula, dict[str, int]]:
    """Retorne os códigos distintos das etapas atribuídas ao servidor.

    Args:
        codigo_rf: Registro funcional do servidor, incluindo zeros à esquerda.
        ano_atribuicao: Ano usado no filtro. Use ``None`` para todos os anos.

    Returns:
        QuerySet avaliado sob demanda com dicionários que contêm
        ``codigo_etapa_ensino``, em ordem crescente e sem duplicatas.
        O QuerySet é vazio quando não há correspondências.
    """
    return repositories.buscar_etapas_ensino_servidor(
        codigo_rf, ano_atribuicao
    )


def buscar_turmas_atribuidas_servidor(
    codigo_rf: str, ano_atribuicao: int | None = None
) -> QuerySet[AtribuicaoAula, dict[str, int | str | datetime | None]]:
    """Retorne as turmas atribuídas ao servidor.

    Args:
        codigo_rf: Registro funcional do servidor, incluindo zeros à esquerda.
        ano_atribuicao: Ano usado no filtro. Use ``None`` para todos os anos.

    Returns:
        QuerySet avaliado sob demanda com um dicionário por atribuição,
        em ordem crescente de ID, com os dados da turma, o ano e as datas,
        o RF normalizado e o código do componente curricular.
        O QuerySet é vazio quando não há correspondências.
    """
    return repositories.buscar_turmas_atribuidas_servidor(
        codigo_rf, ano_atribuicao
    )


def buscar_turmas_disponibilizadas_servidor(
    codigo_rf: str, ano_letivo: int | None = None
) -> QuerySet[AtribuicaoAula, dict[str, int | str | None]]:
    """Retorne as turmas disponibilizadas ao servidor.

    Args:
        codigo_rf: Registro funcional do servidor, incluindo zeros à esquerda.
        ano_letivo: Ano letivo da turma. Use ``None`` para todos os anos.

    Returns:
        QuerySet avaliado sob demanda com dicionários distintos, ordenados
        por ano letivo e código da turma. Cada item contém o ano ou série,
        o ano letivo, o código e o nome da turma, a modalidade, seu código
        e o semestre. O QuerySet é vazio quando não há correspondências.
    """
    return repositories.buscar_turmas_disponibilizadas_servidor(
        codigo_rf, ano_letivo
    )
