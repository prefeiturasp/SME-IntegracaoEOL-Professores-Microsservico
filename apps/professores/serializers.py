"""Serializers do domínio de professores."""

from typing import Any

from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers


class ContratoExternoFiltroSerializer(serializers.Serializer):
    """Valida o CPF sem converter ou remover zeros à esquerda."""

    cpf = serializers.RegexField(r"\A[0-9]{11}\Z", trim_whitespace=False)
    cd_funcao_externa = serializers.ListField(
        source="codigos_funcoes_externas",
        child=serializers.IntegerField(min_value=1, max_value=2147483647),
        allow_empty=False,
        max_length=1000,
        help_text="Informe de 1 a 1000 códigos de funções externas.",
    )


class ContratoExternoSerializer(serializers.Serializer):
    """Serializa os dados de um contrato externo."""

    pessoa_id = serializers.IntegerField()
    cpf = serializers.CharField(source="pessoa.cpf")
    nome = serializers.CharField(source="pessoa.nome")
    ue_codigo = serializers.CharField(source="codigo_unidade_educacao")
    funcao = serializers.IntegerField(source="codigo_funcao_externo")
    dc_funcao_externo = serializers.CharField(
        allow_null=True,
        allow_blank=True,
        help_text="Descrição da função externa.",
    )
    dc_tipo_funcionario_externo = serializers.CharField(
        allow_null=True,
        allow_blank=True,
        help_text="Descrição do tipo de funcionário externo.",
    )
    tipo_ue = serializers.IntegerField(source="codigo_tipo_ue")
    tipo_escola = serializers.IntegerField(source="codigo_tipo_escola")


class BuscaProfessorPorRfQuerySerializer(serializers.Serializer):
    """Valida filtros da busca unificada sem alterar as consultas atuais."""

    dre_id = serializers.CharField(required=False, max_length=20)
    ue_id = serializers.CharField(required=False, max_length=20)
    buscar_outros_cargos = serializers.BooleanField(default=False)
    tipo_busca = serializers.ChoiceField(
        choices=("rf", "rf_dre_ue"),
        required=False,
        help_text=(
            "rf seleciona BuscarPorRf; rf_dre_ue seleciona BuscarPorRfDreUe, "
            "inclusive sem filtros. Se omitido, DRE/UE selecionam rf_dre_ue; "
            "sem localização, usa rf."
        ),
    )


class ProfessorEscolaSerializer(serializers.Serializer):
    """Serializa dados de professor em unidade educacional."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()
    componente_curricular = serializers.CharField(allow_null=True)
    codigo_componente_curricular = serializers.IntegerField(allow_null=True)
    cargo = serializers.CharField(allow_null=True)
    cpf = serializers.CharField(allow_null=True)
    data_inicio_atribuicao = serializers.DateField(allow_null=True)
    data_fim_atribuicao = serializers.DateField(allow_null=True)
    data_inicio_exercicio = serializers.DateField(allow_null=True)
    nome_turma = serializers.CharField(allow_null=True)
    codigo_turma = serializers.IntegerField(allow_null=True)
    turno = serializers.CharField(allow_null=True)
    tipo_turma = serializers.IntegerField(allow_null=True)


class TurmaAtribuidaSerializer(serializers.Serializer):
    """Serializa dados de turma atribuída ao professor."""

    codigo_turma = serializers.IntegerField(allow_null=True)
    nome_turma = serializers.CharField(allow_null=True)
    codigo_escola = serializers.CharField(allow_null=True)
    data_inicio_atribuicao = serializers.DateField(allow_null=True)
    data_fim_atribuicao = serializers.DateField(allow_null=True)
    data_inicio_turma = serializers.DateField(allow_null=True)
    codigo_componente_curricular = serializers.IntegerField(allow_null=True)
    componente_curricular = serializers.CharField(allow_null=True)
    codigo_grade = serializers.IntegerField(allow_null=True)
    codigo_serie_grade = serializers.IntegerField(allow_null=True)
    ano_atribuicao = serializers.IntegerField(allow_null=True)
    ano_letivo = serializers.CharField(allow_null=True)
    codigo_rf = serializers.CharField(allow_null=True)
    disciplina_id = serializers.CharField(allow_null=True)
    disciplina_nome = serializers.CharField(allow_null=True)
    disciplinas_agrupadas_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_null=True,
    )
    nome_professor = serializers.CharField(allow_null=True)
    data_fim_turma = serializers.DateTimeField(allow_null=True)
    ano = serializers.CharField(allow_null=True)
    etapa_ensino = serializers.IntegerField(allow_null=True)


class TurmaAtribuidaUeSerializer(serializers.Serializer):
    """Serializa turma atribuída por vínculo com UE."""

    codigo_escola = serializers.CharField()
    codigo_turma = serializers.IntegerField()
    ano_letivo = serializers.IntegerField()
    modalidade = serializers.CharField(allow_null=True)
    semestre = serializers.IntegerField(allow_null=True)
    codigo_modalidade = serializers.IntegerField(allow_null=True)
    codigo_dre = serializers.CharField(allow_null=True)
    dre = serializers.CharField(allow_null=True)
    dre_abreviacao = serializers.CharField(allow_null=True)
    ue = serializers.CharField(allow_null=True)
    ue_abreviacao = serializers.CharField(allow_null=True)
    nome_turma = serializers.CharField(allow_null=True)
    ano = serializers.CharField(allow_null=True)
    tipo_ue = serializers.CharField(allow_null=True)
    codigo_tipo_ue = serializers.IntegerField(allow_null=True)
    codigo_tipo_escola = serializers.IntegerField(allow_null=True)
    tipo_escola = serializers.CharField(allow_null=True)
    duracao_turno = serializers.IntegerField(allow_null=True)
    tipo_turno = serializers.IntegerField(allow_null=True)


class DisciplinaTurmaAtribuidaUeSerializer(serializers.Serializer):
    """Serializa disciplina atribuída por vínculo com UE."""

    codigo = serializers.IntegerField(source="codigo_componente_curricular")
    descricao = serializers.CharField(source="descricao_componente_curricular")
    codigo_componente_curricular_pai = serializers.IntegerField(
        allow_null=True
    )
    regencia = serializers.BooleanField()
    codigo_componente_territorio_saber = serializers.IntegerField(
        allow_null=True
    )
    territorio_saber = serializers.BooleanField()
    tipo_escola = serializers.CharField(allow_null=True)
    turma_codigo = serializers.IntegerField(source="codigo_turma")
    ano_letivo = serializers.IntegerField()
    professor = serializers.CharField(source="usuario_rf")


class NomePorRFSerializer(serializers.Serializer):
    """Serializa dados de identificação do professor."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()


class ProfessorPerfilSerializer(serializers.Serializer):
    """Serializa dados de perfil do professor."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()
    cpf = serializers.CharField(allow_null=True)
    codigo_escola = serializers.CharField(allow_null=True)
    nome_turma = serializers.CharField(allow_null=True)
    codigo_turma = serializers.IntegerField(allow_null=True)
    cargo = serializers.CharField(allow_null=True)
    data_inicio = serializers.DateField(allow_null=True)
    data_fim = serializers.DateField(allow_null=True)


class AutoCompleteSerializer(serializers.Serializer):
    """Serializa dados resumidos para busca de professores."""

    codigo_rf = serializers.CharField()
    nome_servidor = serializers.CharField()


class ResumoSerializer(serializers.Serializer):
    """Serializa dados resumidos de servidor."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()
    cpf = serializers.CharField(allow_null=True)


class AtribuicaoStatusSerializer(serializers.Serializer):
    """Serializa o status de atribuição na turma."""

    possui_atribuicao = serializers.BooleanField()
    codigo_rf = serializers.CharField()
    codigo_turma = serializers.IntegerField()


class AtribuicaoDataSerializer(serializers.Serializer):
    """Serializa o status de atribuição em uma data."""

    data = serializers.DateField()
    possui_atribuicao = serializers.BooleanField()


class AtribuicaoTurmaSerializer(serializers.Serializer):
    """Serializa o status de atribuição por turma."""

    codigo_turma = serializers.BigIntegerField()
    data_disponibilizacao_aulas = serializers.DateField(allow_null=True)
    data_atribuicao_aula = serializers.DateField(allow_null=True)


class AtribuicaoTurmasListaRequestSerializer(serializers.ListSerializer):
    """Valida a lista de códigos de turma para consulta."""

    child = serializers.RegexField(
        regex=r"^\d+$",
        error_messages={"invalid": "Informe apenas códigos de turma."},
    )
    allow_empty = False


class ProfessorAtribuicaoTurmaDiscSerializer(serializers.Serializer):
    """Serializa a atribuição de professor a uma turma e disciplina."""

    codigo_turma = serializers.CharField(allow_null=True)
    ano_letivo = serializers.CharField(allow_null=True)
    nome_turma = serializers.CharField(allow_null=True)
    data_inicio_atribuicao = serializers.CharField(allow_null=True)
    data_fim_atribuicao = serializers.CharField(allow_null=True)
    data_fim_turma = serializers.CharField(allow_null=True)
    ano_atribuicao = serializers.IntegerField(allow_null=True)
    codigo_rf = serializers.CharField(allow_null=True)
    disciplina_id = serializers.CharField(allow_null=True)
    disciplina_nome = serializers.CharField(allow_null=True)
    disciplinas_agrupadas_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_null=True,
        required=False,
    )
    nome_professor = serializers.CharField(allow_null=True)
    atribuicao_externa = serializers.BooleanField(required=False)


class TitularSerializer(serializers.Serializer):
    """Serializa dados de professor titular."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()
    cpf = serializers.CharField(allow_null=True)


class TitularPorTurmaSerializer(serializers.Serializer):
    """Serializa professor titular por turma."""

    professor_rf = serializers.CharField()
    nome_professor = serializers.CharField()
    disciplina = serializers.CharField(allow_null=True)
    disciplina_id = serializers.CharField(allow_null=True)
    disciplinas_id = serializers.CharField(allow_null=True)
    turma_id = serializers.IntegerField()


class TitularAgrupamentoSerializer(serializers.Serializer):
    """Serializa professor titular com dados de agrupamento."""

    codigo_rf = serializers.CharField()
    nome = serializers.CharField()
    codigo_componente_curricular = serializers.IntegerField(allow_null=True)
    codigo_territorio_saber = serializers.IntegerField(allow_null=True)
    codigo_experiencia_pedagogica = serializers.IntegerField(allow_null=True)


class TitularTurmaSerializer(serializers.Serializer):
    """Serializa professor titular com dados de turma."""

    professor_rf = serializers.CharField()
    nome_professor = serializers.CharField()
    disciplina = serializers.CharField(allow_null=True)
    disciplina_id = serializers.IntegerField(allow_null=True)
    disciplinas_id = serializers.CharField()
    turma_id = serializers.IntegerField()


class UsuarioEolFuncaoAtividadeSerializer(serializers.Serializer):
    """Serialize os dados da função de atividade."""

    TipoEscola = serializers.IntegerField()
    Codigo = serializers.IntegerField()
    Descricao = serializers.CharField(allow_null=True)
    TipoUnidadeEducacao = serializers.IntegerField()
    CodigoUe = serializers.CharField(allow_null=True)
    DescricaoUe = serializers.CharField(allow_null=True)
    CodigoDre = serializers.CharField(allow_null=True)


class UsuarioEolCargoSerializer(serializers.Serializer):
    """Serialize os dados funcionais de um cargo."""

    TipoEscola = serializers.IntegerField()
    Id = serializers.IntegerField()
    Codigo = serializers.IntegerField()
    Descricao = serializers.CharField(allow_null=True)

    PossuiCargoSobrePosto = serializers.BooleanField()

    CodigoCargoSobrePostoReferencia = serializers.IntegerField(
        allow_null=True,
    )

    TipoUnidadeEducacao = serializers.IntegerField()

    ComponentesCurriculares = serializers.ListField(
        child=serializers.IntegerField(),
    )

    CodigoComponenteCurricular = serializers.IntegerField()
    CodigoTurma = serializers.CharField(allow_null=True)
    CodigoUe = serializers.CharField(allow_null=True)
    DescricaoUe = serializers.CharField(allow_null=True)
    CodigoDre = serializers.CharField(allow_null=True)

    FuncaoAtividade = UsuarioEolFuncaoAtividadeSerializer(
        allow_null=True,
    )

    DataAtribuicao = serializers.SerializerMethodField(
        method_name="get_data_atribuicao",
    )

    EhCargoEmei = serializers.BooleanField()
    EhCargoSgp = serializers.BooleanField()
    PossuiFuncaoAtividade = serializers.BooleanField()

    @extend_schema_field(
        {
            "type": "string",
            "nullable": True,
            "example": "2026-02-01T08:00:00",
        }
    )
    def get_data_atribuicao(
        self,
        obj: dict[str, Any],
    ) -> str | None:
        """Formata a data de atribuição no horário local.

        Args:
            obj: Dados funcionais do cargo.

        Returns:
            Data de atribuição em ISO 8601 sem fuso horário ou None.
        """
        data_atribuicao = obj["DataAtribuicao"]

        if data_atribuicao is None:
            return None

        if timezone.is_aware(data_atribuicao):
            data_atribuicao = timezone.localtime(data_atribuicao)

        data_atribuicao = data_atribuicao.replace(tzinfo=None)

        data_formatada = data_atribuicao.isoformat()

        if "." in data_formatada:
            return data_formatada.rstrip("0")

        return data_formatada


class UsuarioEolServidorSerializer(serializers.Serializer):
    """Serialize os dados pessoais e funcionais do servidor."""

    Nome = serializers.CharField(allow_null=True)
    Cpf = serializers.CharField(allow_null=True)
    CodigoRf = serializers.CharField(
        allow_null=True,
        help_text="Registro funcional do servidor.",
    )

    Cargos = UsuarioEolCargoSerializer(
        many=True,
        help_text="Cargos base do servidor.",
    )
    CargosSobrePosto = UsuarioEolCargoSerializer(
        many=True,
        help_text="Cargos sobrepostos às nomeações de origem.",
    )

    FuncoesAtividade = UsuarioEolFuncaoAtividadeSerializer(
        many=True,
        help_text="Funções atividade do servidor.",
    )
    FuncoesExternas = serializers.ListField(
        child=serializers.DictField(),
    )

    TipoLaudo = serializers.CharField(
        allow_null=True,
        help_text="Tipo de laudo do servidor.",
    )
    DataCessasaoLaudo = serializers.DateTimeField(
        allow_null=True,
        help_text="Data de cessação do laudo.",
    )
    CodigoServidor = serializers.IntegerField(
        help_text="Código do servidor no EOL.",
    )

    LaudoDreCodigo = serializers.CharField(allow_null=True)
    LaudoUeCodigo = serializers.CharField(allow_null=True)
    LaudoUeDescricao = serializers.CharField(allow_null=True)
    LaudoTipoEscola = serializers.IntegerField(allow_null=True)
    LaudoTipoUnidade = serializers.IntegerField(allow_null=True)

    EhProfessorSgp = serializers.BooleanField()
    PossuiCargoEmEmei = serializers.BooleanField()
    PossuiCargoSobrePostoEmEmei = serializers.BooleanField()
    EhProfessorEmei = serializers.BooleanField()
    EhProfessorReadaptado = serializers.BooleanField()
    PossuiAfastamentoDefinitivo = serializers.BooleanField()
    LaudoEhValido = serializers.BooleanField()
    PossuiLaudoAtivo = serializers.BooleanField()


class UsuarioEolConsultaSerializer(serializers.Serializer):
    """Valide os parâmetros de identificação do servidor."""

    codigo_servidor = serializers.IntegerField(
        required=False,
        min_value=0,
        max_value=2147483647,
        help_text="Código do servidor.",
    )

    codigo_rf = serializers.CharField(
        required=False,
        max_length=7,
        help_text="Registro funcional do servidor.",
    )

    cpf = serializers.RegexField(
        regex=r"\A[0-9]{11}\Z",
        required=False,
        trim_whitespace=False,
        help_text="CPF do servidor, contendo apenas 11 dígitos.",
    )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Valida a presença de um único identificador do servidor.

        Args:
            attrs: Parâmetros de consulta validados.

        Returns:
            Parâmetros de identificação do servidor.

        Raises:
            serializers.ValidationError: Quando forem informados
                parâmetros desconhecidos ou uma quantidade de
                identificadores diferente de um.
        """
        if set(self.initial_data) - set(self.fields):
            raise serializers.ValidationError(
                "Foram informados parâmetros de consulta inválidos."
            )

        identificadores = (
            attrs.get("codigo_servidor"),
            attrs.get("codigo_rf"),
            attrs.get("cpf"),
        )

        if sum(valor is not None for valor in identificadores) != 1:
            raise serializers.ValidationError(
                "Informe apenas o código do servidor, o RF ou o CPF."
            )

        return attrs


class AnoAtribuicaoQuerySerializer(serializers.Serializer):
    """Valide o filtro de ano das consultas de etapas e turmas atribuídas."""

    ano_atribuicao = serializers.IntegerField(
        required=False,
        min_value=1,
        help_text="Ano da atribuição. Se omitido, consulta todos os anos.",
    )


class AnoLetivoQuerySerializer(serializers.Serializer):
    """Valide o filtro de ano letivo da consulta de turmas disponibilizadas."""

    ano_letivo = serializers.IntegerField(
        required=False,
        min_value=1,
        help_text="Ano letivo da turma. Se omitido, consulta todos os anos.",
    )


class EtapaEnsinoServidorSerializer(serializers.Serializer):
    """Serialize uma etapa de ensino atribuída ao servidor."""

    CD_ETAPA_ENSINO = serializers.IntegerField(source="codigo_etapa_ensino")


class TurmaAtribuidaServidorSerializer(serializers.Serializer):
    """Serialize uma atribuição de turma com os campos da consulta legada."""

    CodigoTurma = serializers.IntegerField(source="codigo_turma_escola")
    NomeTurma = serializers.CharField(
        source="descricao_turma_escola", allow_null=True, allow_blank=True
    )
    an_letivo = serializers.IntegerField(source="ano_atribuicao")
    DataInicioAtribuicao = serializers.DateTimeField(
        source="data_inicio_atribuicao", allow_null=True
    )
    DataFimAtribuicao = serializers.DateTimeField(
        source="data_fim_turma", allow_null=True
    )
    DataFimTurma = serializers.DateTimeField(
        source="data_fim_turma", allow_null=True
    )
    AnoAtribuicao = serializers.IntegerField(source="ano_atribuicao")
    CodigoRF = serializers.CharField(source="codigo_rf_normalizado")
    DisciplinaId = serializers.IntegerField(
        source="codigo_componente_curricular"
    )


class TurmaDisponibilizadaServidorSerializer(serializers.Serializer):
    """Serialize uma turma disponibilizada com os campos da consulta legada."""

    Ano = serializers.CharField(
        source="ano_serie_disponibilizada", allow_null=True, allow_blank=True
    )
    AnoLetivo = serializers.IntegerField(source="ano_atribuicao")
    Codigo = serializers.IntegerField(source="codigo_turma_escola")
    Modalidade = serializers.CharField(
        source="modalidade_disponibilizada", allow_null=True, allow_blank=True
    )
    CodigoModalidade = serializers.IntegerField(
        source="codigo_modalidade_disponibilizada"
    )
    NomeTurma = serializers.CharField(
        source="descricao_turma_escola", allow_null=True, allow_blank=True
    )
    Semestre = serializers.IntegerField(source="semestre_disponibilizada")


class ServidorPorRfSerializer(serializers.Serializer):
    """Seleciona a projeção de login pelo registro funcional."""

    codigo_rf = serializers.CharField(
        max_length=7,
        help_text="Registro funcional. Preserve os zeros à esquerda.",
    )
    historico = serializers.BooleanField(
        required=False,
        default=False,
        help_text="Aplica os critérios de turmas anteriores.",
    )


class ServidorPorCodigoSerializer(serializers.Serializer):
    """Identifica o servidor para consulta de turmas anteriores."""

    codigo_servidor = serializers.IntegerField(
        min_value=0,
        max_value=2147483647,
        help_text="Código do servidor no EOL.",
    )


class ResumoServidorSerializer(serializers.Serializer):
    """Descreve um vínculo cadastral do servidor."""

    Rf = serializers.CharField(help_text="Registro funcional do servidor.")
    Nome = serializers.CharField(help_text="Nome do servidor.")
    Cpf = serializers.CharField(
        allow_null=True,
        help_text="CPF do servidor, quando disponível.",
    )
    TipoEscola = serializers.IntegerField(
        allow_null=True,
        help_text="Código do tipo de escola do vínculo.",
    )
    Cargo = serializers.IntegerField(help_text="Código do cargo no EOL.")
    TipoUnidadeEducacao = serializers.IntegerField(
        allow_null=True,
        help_text="Código do tipo de unidade do vínculo.",
    )
    TipoLaudo = serializers.CharField(
        allow_null=True,
        help_text="Tipo de laudo associado ao vínculo.",
    )


class CargoAtividadeServidorSerializer(serializers.Serializer):
    """Identifica o cargo de origem e sua função ou componente."""

    CdCargo = serializers.IntegerField(help_text="Código do cargo no EOL.")
    CdTipoFuncao = serializers.IntegerField(
        allow_null=True,
        help_text="Código do tipo de função atividade, quando houver.",
    )
    Sobreposto = serializers.BooleanField(
        help_text="Indica se o cargo é sobreposto.",
    )
    CargoBase = serializers.IntegerField(
        help_text="Identificador da nomeação de origem.",
    )
    ComponenteCurricular = serializers.IntegerField(
        allow_null=True,
        help_text="Código do componente curricular ativo, quando houver.",
    )
