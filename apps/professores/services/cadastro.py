"""Consultas e composição do cadastro de servidor."""

from collections.abc import Iterable, Iterator
from typing import Any

from django.utils import timezone

from apps.professores.services.projecoes import (
    _CadastroServidor,
    _projecoes_cadastro,
)
from apps.professores.services.vinculos import (
    _nomeacoes,
)


def _montar_funcao_atividade(
    registro: _CadastroServidor,
) -> dict[str, Any] | None:
    """Monte os dados da função de atividade do servidor.

    Args:
        registro: Registro funcional do servidor.

    Returns:
        Dados da função de atividade ou None quando inexistente.
    """
    if registro.codigo_funcao_atividade is None:
        return None

    return {
        "TipoEscola": registro.tipo_escola_funcao_atividade or 0,
        "Codigo": registro.codigo_funcao_atividade,
        "Descricao": None,
        "TipoUnidadeEducacao": (
            registro.tipo_unidade_educacao_funcao_atividade or 0
        ),
        "CodigoUe": None,
        "DescricaoUe": None,
        "CodigoDre": None,
    }


def _montar_cargo_base(
    registro: _CadastroServidor,
) -> dict[str, Any]:
    """Monte os dados do cargo base e sua função de atividade.

    Args:
        registro: Registro funcional do servidor.

    Returns:
        Dados do cargo base com seus indicadores funcionais.
    """
    cargo: dict[str, Any] = {
        "TipoEscola": registro.tipo_escola_cargo_base or 0,
        "Id": registro.cargo_base_id,
        "Codigo": registro.cargo_base,
        "Descricao": None,
        "CodigoCargoSobrePostoReferencia": (
            registro.codigo_cargo_sobreposto_referencia
        ),
        "TipoUnidadeEducacao": (registro.tipo_unidade_educacao_base or 0),
        "ComponentesCurriculares": [],
        "CodigoComponenteCurricular": (
            registro.codigo_componente_curricular or 0
        ),
        "CodigoTurma": None,
        "CodigoUe": None,
        "DescricaoUe": None,
        "CodigoDre": None,
        "FuncaoAtividade": _montar_funcao_atividade(registro),
        "DataAtribuicao": registro.data_atribuicao,
    }

    return _complementar_cargo(cargo)


def _montar_cargo_sobreposto(
    registro: _CadastroServidor,
) -> dict[str, Any]:
    """Monte os dados do cargo sobreposto do servidor.

    Args:
        registro: Registro funcional do servidor.

    Returns:
        Dados do cargo sobreposto com seus indicadores funcionais.
    """
    cargo: dict[str, Any] = {
        "TipoEscola": registro.tipo_escola_cargo_sobreposto or 0,
        "Id": registro.cargo_sobreposto_id,
        "Codigo": registro.codigo_cargo_sobreposto or 0,
        "Descricao": None,
        "CodigoCargoSobrePostoReferencia": None,
        "TipoUnidadeEducacao": (registro.tipo_unidade_educacao_sobre or 0),
        "ComponentesCurriculares": [],
        "CodigoComponenteCurricular": 0,
        "CodigoTurma": None,
        "CodigoUe": None,
        "DescricaoUe": None,
        "CodigoDre": None,
        "FuncaoAtividade": None,
        "DataAtribuicao": None,
    }

    return _complementar_cargo(cargo)


def _complementar_cargo(cargo: dict[str, Any]) -> dict[str, Any]:
    """Calcula os indicadores de classificação do cargo.

    Args:
        cargo: Dados funcionais do cargo.

    Returns:
        Dados do cargo com os indicadores de classificação.
    """
    tipo_escola = cargo["TipoEscola"]
    tipo_unidade = cargo["TipoUnidadeEducacao"]

    cargo["PossuiCargoSobrePosto"] = (
        cargo["CodigoCargoSobrePostoReferencia"] is not None
    )

    cargo["PossuiFuncaoAtividade"] = cargo["FuncaoAtividade"] is not None

    cargo["EhCargoSgp"] = tipo_escola in (1, 3, 4, 16)

    cargo["EhCargoEmei"] = tipo_escola == 2 or (
        tipo_escola == 17 and tipo_unidade != 3
    )

    return cargo


def _montar_usuario_eol(
    codigo_servidor: int,
    registro: _CadastroServidor | None = None,
) -> dict[str, Any]:
    """Inicialize os dados pessoais e funcionais do servidor.

    Args:
        codigo_servidor: Código do servidor.
        registro: Registro utilizado para preencher os dados pessoais.

    Returns:
        Dados do servidor com suas coleções funcionais inicializadas.
    """
    return {
        "Nome": registro.nome if registro else None,
        "Cpf": registro.cpf if registro else None,
        "CodigoRf": registro.codigo_rf if registro else None,
        "Cargos": [],
        "CargosSobrePosto": [],
        "FuncoesAtividade": [],
        "FuncoesExternas": [],
        "TipoLaudo": registro.tipo_laudo if registro else None,
        "DataCessasaoLaudo": None,
        "CodigoServidor": codigo_servidor,
        "LaudoDreCodigo": None,
        "LaudoUeCodigo": None,
        "LaudoUeDescricao": None,
        "LaudoTipoEscola": None,
        "LaudoTipoUnidade": None,
    }


def _complementar_usuario_eol(
    usuario: dict[str, Any],
) -> dict[str, Any]:
    """Calcula os indicadores funcionais e de laudo do servidor.

    Args:
        usuario: Dados pessoais e funcionais do servidor.

    Returns:
        Dados do servidor com seus indicadores calculados.
    """
    cargos = usuario["Cargos"]
    cargos_sobrepostos = usuario["CargosSobrePosto"]
    tipo_laudo = usuario["TipoLaudo"] or ""

    usuario["EhProfessorSgp"] = any(cargo["EhCargoSgp"] for cargo in cargos)

    usuario["PossuiCargoEmEmei"] = any(
        cargo["EhCargoEmei"] for cargo in cargos
    )

    usuario["PossuiCargoSobrePostoEmEmei"] = any(
        cargo["EhCargoEmei"] for cargo in cargos_sobrepostos
    )

    usuario["EhProfessorEmei"] = (
        usuario["PossuiCargoEmEmei"] or usuario["PossuiCargoSobrePostoEmEmei"]
    )

    usuario["LaudoEhValido"] = True

    usuario["PossuiLaudoAtivo"] = bool(tipo_laudo.strip())

    usuario["EhProfessorReadaptado"] = tipo_laudo.upper() == "R"

    usuario["PossuiAfastamentoDefinitivo"] = tipo_laudo.upper() == "D"

    return usuario


def buscar_usuario_eol(
    codigo_servidor: int | None = None,
    codigo_rf: str | None = None,
    cpf: str | None = None,
) -> dict[str, Any] | None:
    """Obtenha os dados pessoais e funcionais do servidor.

    Args:
        codigo_servidor: Código do servidor.
        codigo_rf: Registro funcional do servidor.
        cpf: CPF do servidor, com 11 dígitos sem pontuação.

    Returns:
        Dados pessoais, cargos base, cargos sobrepostos, funções de
        atividade e indicadores funcionais do servidor. Retorna None
        quando não houver registros correspondentes.

    Raises:
        ValueError: Quando os identificadores forem inválidos, o
            registro funcional não estiver informado ou o CPF estiver
            associado a diferentes identificações funcionais.
    """
    registros = _buscar_vinculos_atuais(
        codigo_servidor=codigo_servidor,
        codigo_rf=codigo_rf,
        cpf=cpf,
    )

    return _agrupar_usuario_eol(registros, codigo_servidor, cpf)


def _buscar_vinculos_atuais(
    codigo_servidor: int | None = None,
    codigo_rf: str | None = None,
    cpf: str | None = None,
) -> Iterator[_CadastroServidor]:
    """Compõe o cadastro atual a partir das nomeações.

    Args:
        codigo_servidor: Código do servidor no EOL.
        codigo_rf: Registro funcional.
        cpf: CPF com 11 dígitos.

    Yields:
        Dados de cada nomeação vigente no formato do cadastro atual.
    """
    agora = timezone.localtime()
    for item in _nomeacoes(
        codigo_servidor=codigo_servidor, codigo_rf=codigo_rf, cpf=cpf
    ):
        yield from _projecoes_cadastro(item, agora, historico=False)


def _buscar_vinculos_historicos(
    codigo_servidor: int,
) -> Iterator[_CadastroServidor]:
    """Busca as nomeações para a consulta histórica por código do EOL.

    Args:
        codigo_servidor: Código do servidor.

    Yields:
        Linhas para a montagem do cadastro funcional de turmas anteriores.
    """
    agora = timezone.localtime()
    for item in _nomeacoes(codigo_servidor=codigo_servidor):
        yield from _projecoes_cadastro(item, agora, historico=True)


def buscar_usuario_historico(codigo_servidor: int) -> dict[str, Any] | None:
    """Monta os vínculos para consulta de turmas anteriores.

    Args:
        codigo_servidor: Código do servidor no EOL.

    Returns:
        Identificação e vínculos históricos ou None se ausente.
    """
    registros = _buscar_vinculos_historicos(codigo_servidor)
    return _agrupar_usuario_eol(registros, codigo_servidor)


def buscar_cadastros_por_rf(
    codigo_rf: str,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Monta os dois cadastros a partir das mesmas nomeações e aulas.

    Args:
        codigo_rf: Registro funcional com zeros à esquerda.

    Returns:
        Cadastro atual e histórico, inclusive quando só há vínculos encerrados.

    Raises:
        ValueError: Se o RF estiver associado a mais de um servidor.
    """
    nomeacoes = _nomeacoes(codigo_rf=codigo_rf)
    codigos = {item.base.codigo_servidor for item in nomeacoes}
    if len(codigos) > 1:
        raise ValueError("RF associado a mais de um servidor.")
    if not codigos:
        return None, None

    codigo = codigos.pop()
    agora = timezone.localtime()
    atuais: list[_CadastroServidor] = []
    anteriores: list[_CadastroServidor] = []
    for item in nomeacoes:
        atuais.extend(_projecoes_cadastro(item, agora, historico=False))
        anteriores.extend(_projecoes_cadastro(item, agora, historico=True))
    return (
        _agrupar_usuario_eol(atuais, codigo),
        _agrupar_usuario_eol(anteriores, codigo),
    )


def _ordem_cadastro(registro: _CadastroServidor) -> tuple[Any, ...]:
    """Define a ordem do cadastro sem depender dos IDs de recarga.

    Args:
        registro: Linha funcional do cadastro atual ou histórico.

    Returns:
        Chave de ordenação por servidor, nomeação, sobreposto e atividade.
    """
    return tuple(
        (valor is not None, valor)
        for valor in (
            registro.codigo_servidor,
            registro.cargo_base_id,
            registro.cargo_sobreposto_id,
            registro.codigo_funcao_atividade,
            registro.data_atribuicao,
            registro.codigo_componente_curricular,
            registro.tipo_escola_cargo_base,
            registro.tipo_unidade_educacao_base,
            registro.tipo_unidade_educacao_funcao_atividade,
            registro.tipo_escola_funcao_atividade,
            registro.tipo_escola_cargo_sobreposto,
            registro.tipo_unidade_educacao_sobre,
        )
    )


def _agrupar_usuario_eol(
    registros: Iterable[_CadastroServidor],
    codigo_servidor: int | None,
    cpf: str | None = None,
) -> dict[str, Any] | None:
    """Agrupa as projeções do servidor preservando os vínculos.

    Args:
        registros: Projeções de cargos e atividades.
        codigo_servidor: Identificador consultado no EOL.
        cpf: Documento usado na consulta, quando informado.

    Returns:
        Usuário com os indicadores calculados ou None.

    Raises:
        ValueError: Se faltar RF ou o CPF identificar mais de um servidor.
    """
    usuarios: dict[tuple[int, str], dict[str, Any]] = {}

    for registro in sorted(registros, key=_ordem_cadastro):
        if registro.codigo_rf is None:
            raise ValueError("Registro funcional não informado.")
        chave = (registro.codigo_servidor, registro.codigo_rf)

        if chave not in usuarios:
            usuarios[chave] = _montar_usuario_eol(
                registro.codigo_servidor,
                registro,
            )

        usuario = usuarios[chave]

        if registro.cargo_base_id > 0:
            usuario["Cargos"].append(_montar_cargo_base(registro))

        cargo_sobreposto_id = registro.cargo_sobreposto_id

        if cargo_sobreposto_id is not None and cargo_sobreposto_id > 0:
            usuario["CargosSobrePosto"].append(
                _montar_cargo_sobreposto(registro)
            )

    if cpf is not None and len(usuarios) > 1:
        raise ValueError(
            "CPF associado a diferentes identificações funcionais."
        )

    if usuarios:
        usuario = next(iter(usuarios.values()))
        return _complementar_usuario_eol(usuario)

    if codigo_servidor == 0:
        return _complementar_usuario_eol(_montar_usuario_eol(0))

    return None
