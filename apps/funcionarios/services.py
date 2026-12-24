"""Regras de negocio do dominio de funcionarios."""

from typing import Any

from django.utils import timezone

from apps.funcionarios import repositories
from apps.professores import services as professores

MENSAGEM_ERRO_LEGADO = repositories.MENSAGEM_ERRO_LEGADO
MENSAGEM_ERRO_PERFIL_SEM_DRE_RF = (
    repositories.MENSAGEM_ERRO_PERFIL_SEM_DRE_RF
)
MENSAGEM_SIGPAE_SEM_DADOS = repositories.MENSAGEM_SIGPAE_SEM_DADOS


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


def cargos_funcionario(registro_funcional: str) -> Any:
    """Lista cargos do funcionario por registro funcional.

    Args:
        registro_funcional: Registro funcional do servidor consultado.

    Returns:
        Vínculos funcionais encontrados.
    """
    return repositories.cargos_funcionario(registro_funcional)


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
