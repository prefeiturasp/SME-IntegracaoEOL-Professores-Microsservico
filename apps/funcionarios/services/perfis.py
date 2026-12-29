"""Consultas de perfis e acessos por sistema."""

from typing import Any

from apps.funcionarios import repositories

MENSAGEM_ERRO_LEGADO = repositories.MENSAGEM_ERRO_LEGADO


MENSAGEM_ERRO_PERFIL_SEM_DRE_RF = repositories.MENSAGEM_ERRO_PERFIL_SEM_DRE_RF


MENSAGEM_SIGPAE_SEM_DADOS = repositories.MENSAGEM_SIGPAE_SEM_DADOS


def funcionarios_conecta_formacao(filtros: dict[str, Any]) -> Any:
    """Lista funcionários elegíveis para o Conecta Formação.

    Args:
        filtros: Filtros recebidos na consulta.

    Returns:
        Funcionários compatíveis com os filtros informados.
    """
    return repositories.funcionarios_conecta_formacao(filtros)


def usuarios_conecta_formacao(perfis: list) -> list[dict]:
    """Lista usuários do Conecta Formação por perfis.

    Args:
        perfis: Perfis consultados.

    Returns:
        Lista de usuários encontrados.
    """
    return repositories.usuarios_conecta_formacao(perfis)


def usuarios_sgp_por_perfil(
    id_perfil: str,
    codigo_dre: str | None = None,
    codigo_ue: str | None = None,
    codigo_rf: str | None = None,
    nome_servidor: str | None = None,
) -> list[dict]:
    """Lista usuarios SGP por perfil.

    Args:
        id_perfil: Identificador do perfil SGP usado na consulta.
        codigo_dre: Código EOL da DRE usada na consulta.
        codigo_ue: Código EOL da unidade educacional consultada.
        codigo_rf: Registro funcional do professor ou servidor consultado.
        nome_servidor: Trecho do nome do servidor usado como filtro.

    Returns:
        Lista de usuários encontrados.
    """
    return repositories.usuarios_sgp_por_perfil(
        id_perfil,
        codigo_dre=codigo_dre,
        codigo_ue=codigo_ue,
        codigo_rf=codigo_rf,
        nome_servidor_param=nome_servidor,
    )


def funcionarios_sgp_dre(
    id_perfil: str,
    codigo_dre: str,
    codigo_ue: str | None = None,
    codigo_rf: str | None = None,
    nome_servidor: str | None = None,
    codigo_funcao_atividade: str | None = None,
) -> list[dict]:
    """Lista funcionarios SGP por DRE e perfil.

    Args:
        id_perfil: Identificador do perfil SGP usado na consulta.
        codigo_dre: Código EOL da DRE usada na consulta.
        codigo_ue: Código EOL da unidade educacional consultada.
        codigo_rf: Registro funcional do professor ou servidor consultado.
        nome_servidor: Trecho do nome do servidor usado como filtro.
        codigo_funcao_atividade: Código da função de atividade usada no filtro.

    Returns:
        Lista de funcionários encontrados.
    """
    return repositories.funcionarios_sgp_dre(
        id_perfil,
        codigo_dre,
        codigo_ue=codigo_ue,
        codigo_rf=codigo_rf,
        nome_servidor_param=nome_servidor,
        codigo_funcao_atividade=(
            int(codigo_funcao_atividade) if codigo_funcao_atividade else None
        ),
    )


def acesso_sondagem(codigo_rf: str) -> bool:
    """Verifica se o professor tem acesso a sondagem.

    Args:
        codigo_rf: Registro funcional do professor ou servidor consultado.

    Returns:
        Resultado booleano da validação solicitada.
    """
    return repositories.acesso_sondagem(codigo_rf)


def funcionarios_por_unidade_perfis(
    codigo_dre_ue: str,
    perfis: list,
) -> list[dict]:
    """Lista funcionarios de unidade por perfis de sistema.

    Args:
        codigo_dre_ue: Código EOL usado na consulta.
        perfis: Perfis usados para filtrar os funcionários.

    Returns:
        Lista de funcionários encontrados.
    """
    if not perfis:
        return []
    resultado = repositories.funcionarios_por_unidade_perfis(
        codigo_dre_ue,
        perfis,
    )
    if not resultado:
        return []
    return resultado


def logins_admins_sme_por_perfis(perfis: list) -> list[str]:
    """Lista logins de administradores SME por perfis.

    Args:
        perfis: Perfis usados para filtrar os administradores.

    Returns:
        Lista de logins encontrados.
    """
    if not perfis:
        return []
    resultado = repositories.logins_admins_sme_por_perfis(perfis)
    if not resultado:
        return []
    return resultado


def dados_sigpae(codigo_rf: str) -> dict | None:
    """Retorna dados de funcionario para o SIGPAE.

    Args:
        codigo_rf: Registro funcional consultado.

    Returns:
        Dados encontrados ou ``None`` quando não houver resultado.
    """
    return repositories.dados_sigpae_por_rf(codigo_rf)


def perfil_placeholder_invalido(id_perfil: str) -> bool:
    """Verifica se o perfil informado representa um placeholder.

    Args:
        id_perfil: Identificador do perfil SGP usado na consulta.

    Returns:
        Indica se o perfil informado é um placeholder.
    """
    return repositories.perfil_placeholder_invalido(id_perfil)
