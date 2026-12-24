"""Regras de negocio do dominio de professores."""

from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import date, datetime
from itertools import product
from typing import Any, NamedTuple

from django.db.models import QuerySet
from django.utils import timezone

from apps.professores import repositories
from apps.professores.models import (
    AtribuicaoAula,
    ContratoExterno,
    ServidorVinculo,
)

_ESCOLAS = (1, 3, 4, 16, 2, 17, 20, 28, 31)
_CARGOS_HISTORICOS = (
    3239,
    3247,
    3255,
    3263,
    3271,
    3280,
    3298,
    3301,
    3336,
    3344,
    3840,
    3859,
    3867,
    3874,
    3883,
    3884,
)
_SOBREPOSTO = "cargo_sobreposto"
_FUNCAO = "funcao_atividade"


@dataclass(frozen=True)
class ResultadoServico:
    """Representa o resultado produzido pela camada de serviço."""

    payload: Any
    status_code: int = 200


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
    """Seleciona uma das buscas existentes, preservando suas regras.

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


@dataclass(frozen=True, kw_only=True)
class _CadastroServidor:
    """Combinação de vínculos e aula usada na resposta por servidor."""

    codigo_servidor: int
    codigo_rf: str | None
    nome: str
    cpf: str | None
    tipo_laudo: str | None
    cargo_base_id: int
    cargo_base: int | None
    codigo_cargo_sobreposto_referencia: int | None
    codigo_componente_curricular: int | None
    data_atribuicao: datetime | None
    tipo_escola_cargo_base: int | None
    tipo_unidade_educacao_base: int | None
    cargo_sobreposto_id: int | None
    codigo_cargo_sobreposto: int | None
    tipo_escola_cargo_sobreposto: int | None
    tipo_unidade_educacao_sobre: int | None
    codigo_funcao_atividade: int | None
    tipo_escola_funcao_atividade: int | None
    tipo_unidade_educacao_funcao_atividade: int | None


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
        "TipoUnidadeEducacao": (
            registro.tipo_unidade_educacao_base or 0
        ),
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
        "TipoUnidadeEducacao": (
            registro.tipo_unidade_educacao_sobre or 0
        ),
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

    cargo["PossuiFuncaoAtividade"] = (
        cargo["FuncaoAtividade"] is not None
    )

    cargo["EhCargoSgp"] = tipo_escola in (1, 3, 4, 16)

    cargo["EhCargoEmei"] = (
        tipo_escola == 2
        or (tipo_escola == 17 and tipo_unidade != 3)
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

    usuario["EhProfessorSgp"] = any(
        cargo["EhCargoSgp"] for cargo in cargos
    )

    usuario["PossuiCargoEmEmei"] = any(
        cargo["EhCargoEmei"] for cargo in cargos
    )

    usuario["PossuiCargoSobrePostoEmEmei"] = any(
        cargo["EhCargoEmei"] for cargo in cargos_sobrepostos
    )

    usuario["EhProfessorEmei"] = (
        usuario["PossuiCargoEmEmei"]
        or usuario["PossuiCargoSobrePostoEmEmei"]
    )

    usuario["LaudoEhValido"] = True

    usuario["PossuiLaudoAtivo"] = bool(tipo_laudo.strip())

    usuario["EhProfessorReadaptado"] = tipo_laudo.upper() == "R"

    usuario["PossuiAfastamentoDefinitivo"] = (
        tipo_laudo.upper() == "D"
    )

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


class _Cargo(NamedTuple):
    """Dados de uma origem elegível para o resumo ou a lista de cargos."""

    codigo: int
    escola: int | None
    unidade: int | None
    sobreposto: bool = False
    funcao: int | None = None
    componente: int | None = None


@dataclass
class _Nomeacao:
    """Agrupa as origens sem confundir nomeações de um mesmo RF."""

    base: ServidorVinculo
    origens: dict[str, list[ServidorVinculo]] = field(
        default_factory=lambda: defaultdict(list)
    )
    aulas: list[AtribuicaoAula] = field(default_factory=list)

    def sobrepostos(self, agora: datetime) -> Iterator[ServidorVinculo]:
        """Seleciona sobrepostos vigentes no instante da consulta.

        Args:
            agora: Instante de referência.

        Yields:
            Sobrepostos sem término ou com término futuro.
        """
        for item in self.origens[_SOBREPOSTO]:
            if item.fim is None or item.fim > agora:
                yield item

    def laudos(self, agora: datetime, historico: bool) -> set[str | None]:
        """Seleciona os tipos de laudo para o resumo por RF.

        Args:
            agora: Instante para verificar a cessação.
            historico: Aplica o filtro de turmas anteriores.

        Returns:
            Tipos distintos, incluindo nulo apenas se a origem permitir.
        """
        laudos = self.origens["laudo"]
        if not laudos:
            return {None}
        return {
            item.tipo_laudo
            for item in laudos
            if not historico
            or item.inicio is None
            or (
                item.tipo_laudo == "R"
                and (item.fim is None or item.fim >= agora)
            )
        }


def _nomeacoes(
    *,
    codigo_servidor: int | None = None,
    codigo_rf: str | None = None,
    cpf: str | None = None,
) -> list[_Nomeacao]:
    """Agrupa os vínculos e as aulas por cargo base.

    Args:
        codigo_servidor: Código do servidor no EOL.
        codigo_rf: Registro funcional do servidor.
        cpf: CPF do servidor.

    Returns:
        Nomeações com suas origens e aulas, inclusive as sem atribuição.
    """
    linhas = repositories.buscar_vinculos_servidor(
        codigo_servidor=codigo_servidor, codigo_rf=codigo_rf, cpf=cpf
    )
    bases = {
        linha.cargo_base_id: _Nomeacao(linha)
        for linha in linhas
        if linha.origem == "cargo_base"
    }
    for linha in linhas:
        if linha.origem != "cargo_base" and linha.cargo_base_id in bases:
            bases[linha.cargo_base_id].origens[linha.origem].append(linha)
    aulas = repositories.buscar_atribuicoes_por_nomeacoes(bases.keys())
    for aula in aulas:
        bases[aula.cargo_base_id].aulas.append(aula)
    return list(bases.values())


def _origens(
    nomeacao: _Nomeacao, agora: datetime, historico: bool
) -> Iterator[ServidorVinculo]:
    """Aplica os períodos de lotação e função usados nas consultas por RF.

    Args:
        nomeacao: Vínculos do cargo base.
        agora: Instante da consulta.
        historico: Seleciona os anos anteriores para a lista de cargos.

    Yields:
        Lotações, sobrepostos e funções elegíveis.
    """
    lotacoes = nomeacao.origens["lotacao"]
    if historico:
        elegiveis = [
            v
            for v in lotacoes
            if v.fim is not None
            and 2014 <= timezone.localtime(v.fim).year < agora.year
        ]
    else:
        elegiveis = [v for v in lotacoes if v.fim is None]
        yield from (v for v in nomeacao.origens[_FUNCAO] if v.fim is None)
    yield from elegiveis
    if elegiveis or (not historico and not lotacoes):
        yield from nomeacao.sobrepostos(agora)


def _aula_elegivel(
    aula: AtribuicaoAula, ano: int, historico: bool, resumo: bool
) -> bool:
    """Distingue o ano da data da aula do ano letivo da atribuição.

    Args:
        aula: Atribuição da nomeação.
        ano: Ano corrente.
        historico: Consulta de cargos de anos anteriores.
        resumo: Consulta cadastral por RF.

    Returns:
        Se a aula participa da projeção solicitada.
    """
    if not aula.unidade_atribuicao_valida or aula.dt_cancelamento:
        return False
    data = aula.data_atribuicao_origem
    ano_aula = timezone.localtime(data).year if data else None
    if historico:
        return ano_aula is not None and 2014 <= ano_aula < ano
    referencia = ano_aula if resumo else aula.ano_atribuicao
    return referencia == ano and aula.dt_disponibilizacao_aulas_origem is None


def _cargos(
    nomeacao: _Nomeacao,
    agora: datetime,
    *,
    historico: bool = False,
    resumo: bool = False,
) -> Iterator[_Cargo]:
    """Combina as origens funcionais e as aulas para consultas por RF.

    Args:
        nomeacao: Cargo base e respectivas origens.
        agora: Instante da consulta.
        historico: Aplica o recorte de cargos de anos anteriores.
        resumo: Usa a data da aula na consulta cadastral.

    Yields:
        Dados de cargo e unidade de cada origem elegível.
    """
    for v in _origens(nomeacao, agora, historico):
        if v.cargo_valido and v.unidade_valida and v.codigo_cargo is not None:
            yield _Cargo(
                v.codigo_cargo,
                v.tipo_escola,
                v.tipo_unidade,
                v.origem == _SOBREPOSTO,
                v.codigo_funcao,
            )
    base = nomeacao.base
    if not base.cargo_valido or base.codigo_cargo is None:
        return
    if not historico and base.fim is not None:
        return
    for aula in nomeacao.aulas:
        if _aula_elegivel(aula, agora.year, historico, resumo):
            yield _Cargo(
                base.codigo_cargo,
                aula.tipo_escola_atribuicao,
                aula.tipo_unidade_atribuicao,
                componente=(
                    aula.codigo_componente_curricular
                    if aula.componente_ativo
                    else None
                ),
            )


def buscar_resumo_servidor(
    rf: str, *, historico: bool
) -> list[dict[str, Any]]:
    """Consulta a identificação e o enquadramento funcional por RF.

    Args:
        rf: Registro funcional, preservando zeros à esquerda.
        historico: Restringe os laudos, mantendo os vínculos atuais.

    Returns:
        Combinações distintas de cadastro, cargo, tipos de unidade e laudo.
    """
    agora = timezone.localtime()
    resultados = {}
    for item in _nomeacoes(codigo_rf=rf):
        base = item.base
        for cargo, laudo in product(
            _cargos(item, agora, resumo=True), item.laudos(agora, historico)
        ):
            dados = {
                "Rf": base.codigo_rf,
                "Nome": base.nome,
                "Cpf": base.cpf,
                "Cargo": cargo.codigo,
                "TipoEscola": cargo.escola,
                "TipoUnidadeEducacao": cargo.unidade,
                "TipoLaudo": laudo,
            }
            resultados[tuple(dados.values())] = dados
    return list(resultados.values())


def buscar_cargos_atividades(
    rf: str, *, historico: bool
) -> list[dict[str, Any]]:
    """Consulta os cargos e componentes usados para relacionar perfis.

    Args:
        rf: Registro funcional.
        historico: Agrupa o maior componente ativo de anos anteriores.

    Returns:
        Cargos distintos por nomeação, função, sobreposto e componente.
    """
    agora = timezone.localtime()
    grupos: dict[tuple[int, int, bool, int | None], set[int | None]] = (
        defaultdict(set)
    )
    for item in _nomeacoes(codigo_rf=rf):
        for cargo in _cargos(item, agora, historico=historico):
            if historico and cargo.codigo not in _CARGOS_HISTORICOS:
                continue
            if not historico and cargo.escola not in (*_ESCOLAS, None):
                continue
            chave = (
                item.base.cargo_base_id,
                cargo.codigo,
                cargo.sobreposto,
                cargo.funcao,
            )
            grupos[chave].add(cargo.componente)
    resultado = []
    for (base, codigo, sobre, funcao), componentes in grupos.items():
        if historico:
            componentes = {
                max((c for c in componentes if c is not None), default=None)
            }
        for componente in sorted(componentes, key=lambda c: c or 0):
            resultado.append(
                {
                    "CargoBase": base,
                    "CdCargo": codigo,
                    "CdTipoFuncao": funcao,
                    "Sobreposto": sobre,
                    "ComponenteCurricular": componente,
                }
            )
    return resultado


def _encerrados(
    linhas: list[ServidorVinculo], agora: datetime
) -> list[ServidorVinculo]:
    """Seleciona lotações e funções encerradas a partir de 2014.

    Args:
        linhas: Lotações ou funções de uma nomeação.
        agora: Limite superior exclusivo.

    Returns:
        Vínculos encerrados, exigindo cancelamento anterior para funções.
    """
    inicio = agora.replace(
        year=2014, month=1, day=1, hour=0, minute=0, second=0, microsecond=0
    )
    return [
        v
        for v in linhas
        if v.fim is not None
        and inicio <= v.fim < agora
        and (
            v.origem != _FUNCAO
            or (v.cancelamento is not None and v.cancelamento < agora)
        )
    ]


class _Atividade(NamedTuple):
    """Dados de função que dependem da unidade resolvida no EOL."""

    codigo: int | None
    escola: int | None
    unidade: int | None
    data: datetime | None


class _Aula(NamedTuple):
    """Campos da aula que distinguem as projeções do cadastro."""

    componente: int | None
    data: datetime | None
    escola: int | None


def _atividades_atuais(
    item: _Nomeacao, agora: datetime
) -> Iterator[_Atividade]:
    """Resolve a unidade direta e a referência de tipo 3 da função.

    Args:
        item: Nomeação com suas funções.
        agora: Instante de referência.

    Yields:
        Uma combinação para cada unidade elegível. Sem unidade, a função
        mantém a escola de origem e a data de designação.
    """
    for funcao in item.origens[_FUNCAO]:
        if funcao.fim is None:
            if funcao.cancelamento is not None:
                continue
        elif funcao.fim <= agora:
            continue
        tipos = []
        if funcao.unidade_valida and funcao.tipo_unidade != 3:
            tipos.append(funcao.tipo_unidade)
        if funcao.tem_referencia_tipo_3:
            tipos.append(3)
        for tipo in tipos or [None]:
            escola = funcao.tipo_escola
            yield _Atividade(
                funcao.codigo_funcao,
                escola if escola is not None else tipo,
                tipo,
                funcao.inicio,
            )


def _aulas_cadastro(
    item: _Nomeacao, agora: datetime, historico: bool
) -> set[_Aula]:
    """Seleciona aulas distintas conforme o recorte do cadastro.

    Args:
        item: Nomeação e aulas.
        agora: Referência do ano letivo.
        historico: Usa a data da aula desde 2014, inclusive se cancelada.

    Returns:
        Aulas elegíveis ou uma combinação vazia para preservar o cargo.
    """
    aulas = set()
    for aula in item.aulas:
        data = aula.data_atribuicao_origem
        if historico:
            if data is not None and timezone.localtime(data).year >= 2014:
                aulas.add(_Aula(aula.codigo_componente_curricular, data, None))
        elif aula.ano_atribuicao == agora.year and not aula.dt_cancelamento:
            aulas.add(
                _Aula(
                    aula.codigo_componente_curricular,
                    data,
                    aula.tipo_escola_atribuicao,
                )
            )
    return aulas or {_Aula(None, None, None)}


def _projecoes_cadastro(
    item: _Nomeacao, agora: datetime, *, historico: bool
) -> Iterator[_CadastroServidor]:
    """Combina lotações, funções, sobrepostos e aulas da mesma nomeação.

    Args:
        item: Nomeação e vínculos.
        agora: Instante de referência da consulta.
        historico: Usa os critérios de turmas anteriores.

    Yields:
        Combinações distintas dos campos de retorno, mesmo sem aula.
    """
    base = item.base
    lotacoes: list[ServidorVinculo | None]
    atividades: list[_Atividade]
    laudo = None
    if historico:
        lotacoes = [*_encerrados(item.origens["lotacao"], agora)]
        atividades = [
            _Atividade(f.codigo_funcao, f.tipo_escola, f.tipo_unidade, f.fim)
            for f in _encerrados(item.origens[_FUNCAO], agora)
        ]
    else:
        if base.fim is not None or base.cancelamento is not None:
            return
        lotacoes = [
            v
            for v in item.origens["lotacao"]
            if v.cancelamento is None
            and (
                v.fim is None
                or timezone.localtime(v.fim).date() >= agora.date()
            )
        ]
        atividades = list(_atividades_atuais(item, agora))
        laudo = max(
            (v for v in item.origens["laudo"] if v.fim is None),
            key=lambda v: v.codigo_laudo or 0,
            default=None,
        )
    sobrepostos: list[ServidorVinculo | None] = list(item.sobrepostos(agora))
    vistos = set()
    for lot, func, sobre, aula in product(
        lotacoes or [None],
        atividades or [_Atividade(None, None, None, None)],
        sobrepostos or [None],
        _aulas_cadastro(item, agora, historico),
    ):
        data_lotacao = lot and (lot.fim if historico else lot.inicio)
        escola = (
            aula.escola if aula.escola is not None else lot and lot.tipo_escola
        )
        registro = _CadastroServidor(
            codigo_servidor=base.codigo_servidor,
            codigo_rf=base.codigo_rf,
            nome=base.nome,
            cpf=None if historico else base.cpf,
            tipo_laudo=laudo and laudo.tipo_laudo,
            cargo_base_id=base.cargo_base_id,
            cargo_base=base.codigo_cargo,
            codigo_cargo_sobreposto_referencia=(
                None if historico else sobre and sobre.codigo_cargo
            ),
            codigo_componente_curricular=aula.componente,
            data_atribuicao=aula.data or data_lotacao or func.data,
            tipo_escola_cargo_base=escola,
            tipo_unidade_educacao_base=lot and lot.tipo_unidade,
            cargo_sobreposto_id=sobre and sobre.cargo_sobreposto_id,
            codigo_cargo_sobreposto=sobre and sobre.codigo_cargo,
            tipo_escola_cargo_sobreposto=(
                sobre.tipo_escola if sobre and sobre.unidade_valida else None
            ),
            tipo_unidade_educacao_sobre=sobre and sobre.tipo_unidade,
            codigo_funcao_atividade=func.codigo,
            tipo_escola_funcao_atividade=func.escola,
            tipo_unidade_educacao_funcao_atividade=func.unidade,
        )
        if registro not in vistos:
            vistos.add(registro)
            yield registro



def _buscar_vinculos_atuais(
    codigo_servidor: int | None = None,
    codigo_rf: str | None = None,
    cpf: str | None = None,
) -> Iterator[_CadastroServidor]:
    """Compõe o cadastro atual sem consultar a tabela usuario_eol_servidor.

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
            usuario["Cargos"].append(
                _montar_cargo_base(registro)
            )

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
        return _complementar_usuario_eol(
            _montar_usuario_eol(0)
        )

    return None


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
