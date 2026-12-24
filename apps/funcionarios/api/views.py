"""Views do domínio de funcionários."""

from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.cache_leitura import obter_ou_calcular
from apps.funcionarios import services
from apps.funcionarios.serializers import (
    BuscarFuncionariosFiltroSerializer,
    CargoFuncionarioSerializer,
    ConectaFormacaoFiltroSerializer,
    ConectaFormacaoSerializer,
    ContextoFuncionalSgpFiltroSerializer,
    ContextoFuncionalSgpSerializer,
    DadosSigpaeSerializer,
    DreUeCargoSerializer,
    FuncionarioExternoCpfSerializer,
    FuncionarioFuncaoExternaSerializer,
    FuncionarioPerfilSerializer,
    FuncionariosSGPDreFiltroSerializer,
    FuncionariosUEFiltroSerializer,
    FuncionariosUEQuerySerializer,
    FuncionarioUESerializer,
    ListaTextoSerializer,
    ListaUUIDSerializer,
    NomeCPFServidorSerializer,
    ResumoFuncionarioExternoSerializer,
    ResumoFuncionarioSerializer,
    ResumoPorCpfFiltroSerializer,
    SupervisoresFiltroSerializer,
    SupervisorSerializer,
    UsuarioConectaFormacaoSerializer,
    UsuarioSGPSerializer,
    UsuariosSGPFiltroSerializer,
)

_TAG_FUNC = ["Funcionarios"]
_TAG_ESCOLA_FUNC = ["FuncionariosUnidadeEducacional"]
_TAG_PERFIL = ["Perfis SGP"]
_TAG_ACESSO = ["Acessos"]
_FILTROS_CONECTA_FORMACAO = (
    ("codigos_cargos", int),
    ("codigos_funcoes", int),
    ("codigo_modalidade", int),
    ("anos_turma", str),
    ("codigos_dres", str),
    ("codigos_componentes_curriculares", int),
)


class FuncionariosPorUEView(APIView):
    """Lista funcionários de uma unidade educacional."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionarios de uma UE",
        parameters=[
            OpenApiParameter("codigo_ue", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "cargos",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
            OpenApiParameter(
                "funcoes_atividades",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
            OpenApiParameter(
                "funcoes_externas",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
        ],
        responses={200: FuncionarioUESerializer(many=True), 400: dict},
    )
    def get(self, request: Request, codigo_ue: str) -> Response:
        """Lista funcionários de uma unidade educacional.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_ue: Código EOL da unidade educacional consultada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = FuncionariosUEQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        resultado = services.funcionarios_por_ue(
            codigo_ue,
            filtros=serializer.validated_data,
        )
        return Response(resultado)


class FuncionariosUEView(APIView):
    """Lista funcionários ativos de uma unidade educacional."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Funcionários ativos de uma UE",
        parameters=[
            OpenApiParameter("codigo_ue", str, OpenApiParameter.PATH),
        ],
        request=FuncionariosUEFiltroSerializer,
        responses={200: FuncionarioUESerializer(many=True), 400: dict},
    )
    def post(self, request: Request, codigo_ue: str) -> Response:
        """Lista funcionários ativos de uma unidade educacional.

        O campo de login depende da Identidade para indicar se o
        funcionário possui usuário vinculado.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_ue: Código EOL da unidade educacional consultada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = FuncionariosUEFiltroSerializer(data=request.data or {})
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        resultado = services.funcionarios_ue(
            codigo_ue,
            filtros={},
            codigos_rfs=serializer.validated_data["codigosRfs"],
            filtro=serializer.validated_data["filtro"],
        )
        return Response(resultado)


class FuncionariosCargosQueryView(APIView):
    """Lista funcionários de uma unidade por cargos."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionários de uma UE por lista de cargos (query)",
        parameters=[
            OpenApiParameter("ue_codigo", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "cargos",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
            OpenApiParameter(
                "dre_codigo", str, OpenApiParameter.QUERY, required=False
            ),
        ],
        responses={200: FuncionarioUESerializer(many=True)},
    )
    def get(self, request: Request, ue_codigo: str) -> Response:
        """Lista funcionários de uma unidade por cargos.

        Args:
            request: Requisição HTTP recebida pela API.
            ue_codigo: Código EOL da unidade educacional consultada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionarios_por_lista_cargos(
            ue_codigo,
            request.query_params.getlist("cargos"),
        )
        return Response(resultado)


class FuncionariosFuncaoAtividadeView(APIView):
    """Lista funcionários de uma unidade por função de atividade."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionários de uma UE por função de atividade",
        parameters=[
            OpenApiParameter("codigo_ue", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "codigo_funcao_atividade", int, OpenApiParameter.PATH
            ),
        ],
        responses={200: FuncionarioUESerializer(many=True)},
    )
    def get(
        self,
        request: Request,
        codigo_ue: str,
        codigo_funcao_atividade: int | None = None,
    ) -> Response:
        """Lista funcionários de uma unidade por função de atividade.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_ue: Código EOL da unidade educacional consultada.
            codigo_funcao_atividade: Código da função de atividade filtrada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionarios_por_funcao_atividade(
            codigo_ue, codigo_funcao_atividade or 0
        )
        return Response(resultado)


class FuncionariosFuncoesAtividadesQueryView(APIView):
    """Lista funcionários por funções de atividade."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionários de UE por lista de funções de atividade",
        parameters=[
            OpenApiParameter("ue_codigo", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "funcoes_atividades",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
            OpenApiParameter(
                "dre_codigo", str, OpenApiParameter.QUERY, required=True
            ),
        ],
        responses={200: FuncionarioUESerializer(many=True)},
    )
    def get(self, request: Request, ue_codigo: str) -> Response:
        """Lista funcionários por funções de atividade.

        Args:
            request: Requisição HTTP recebida pela API.
            ue_codigo: Código EOL da unidade educacional consultada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionarios_por_lista_funcoes_atividade(
            ue_codigo,
            request.query_params.getlist("funcoes_atividades"),
        )
        return Response(resultado)


class FuncionariosFuncaoExternaView(APIView):
    """Lista funcionários externos de uma unidade por função."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionários de uma UE por função externa",
        parameters=[
            OpenApiParameter("codigo_ue", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "codigo_funcao_externa", int, OpenApiParameter.PATH
            ),
        ],
        responses={200: FuncionarioFuncaoExternaSerializer(many=True)},
    )
    def get(
        self,
        request: Request,
        codigo_ue: str,
        codigo_funcao_externa: int | None = None,
    ) -> Response:
        """Lista funcionários externos de uma unidade por função.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_ue: Código EOL da unidade educacional consultada.
            codigo_funcao_externa: Código da função externa usada no filtro.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionarios_por_funcao_externa(
            codigo_ue, codigo_funcao_externa or 0
        )
        return Response(resultado)


class FuncionariosFuncoesExternasQueryView(APIView):
    """Lista funcionários externos de uma unidade por funções."""

    @extend_schema(
        tags=_TAG_ESCOLA_FUNC,
        summary="Funcionários de UE por lista de funções externas",
        parameters=[
            OpenApiParameter("ue_codigo", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "funcoes",
                int,
                OpenApiParameter.QUERY,
                required=False,
                many=True,
            ),
            OpenApiParameter(
                "dre_codigo", str, OpenApiParameter.QUERY, required=False
            ),
        ],
        responses={200: FuncionarioFuncaoExternaSerializer(many=True)},
    )
    def get(self, request: Request, ue_codigo: str) -> Response:
        """Lista funcionários externos de uma unidade por funções.

        Args:
            request: Requisição HTTP recebida pela API.
            ue_codigo: Código EOL da unidade educacional consultada.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionarios_por_lista_funcoes_externas(
            ue_codigo,
            request.query_params.getlist("funcoes"),
        )
        return Response(resultado)


class CargosFuncionarioView(APIView):
    """Lista cargos do funcionário por registro funcional."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter cargos do funcionário por RF",
        parameters=[
            OpenApiParameter("registro_funcional", str, OpenApiParameter.PATH),
        ],
        responses={200: CargoFuncionarioSerializer(many=True)},
    )
    def get(self, request: Request, registro_funcional: str) -> Response:
        """Lista cargos do funcionário por registro funcional.

        Args:
            request: Requisição HTTP recebida pela API.
            registro_funcional: Registro funcional do servidor consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        vinculos = services.cargos_funcionario(registro_funcional)
        serializer = CargoFuncionarioSerializer(vinculos, many=True)
        return Response(serializer.data)


class ConectaFormacaoView(APIView):
    """Lista funcionários elegíveis para o Conecta Formação."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter registros funcionais para o Conecta Formação",
        parameters=[
            *[
                OpenApiParameter(
                    destino,
                    tipo,
                    OpenApiParameter.QUERY,
                    required=False,
                    many=True,
                )
                for destino, tipo in _FILTROS_CONECTA_FORMACAO
            ],
            OpenApiParameter(
                "eh_tipo_jornada_jeif",
                bool,
                OpenApiParameter.QUERY,
                required=False,
            ),
        ],
        responses={200: ConectaFormacaoSerializer(many=True), 400: dict},
    )
    def get(self, request: Request) -> Response:
        """Lista funcionários elegíveis para o Conecta Formação.

        Args:
            request: Requisição HTTP recebida pela API.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = ConectaFormacaoFiltroSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        filtros = dict(serializer.validated_data)
        resultado = obter_ou_calcular(
            "p44",
            filtros,
            lambda: list(
                ConectaFormacaoSerializer(
                    services.funcionarios_conecta_formacao(filtros), many=True
                ).data
            ),
        )
        return Response(resultado)


class UsuariosConectaFormacaoView(APIView):
    """Lista usuários do Conecta Formação por perfis."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter usuários do Conecta Formação por perfis",
        request=list[str],
        responses={
            200: UsuarioConectaFormacaoSerializer(many=True),
            204: None,
            400: dict,
        },
    )
    def post(self, request: Request) -> Response:
        """Lista usuários do Conecta Formação por perfis.

        Args:
            request: Requisição HTTP recebida pela API.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = ListaUUIDSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        resultado = services.usuarios_conecta_formacao(
            serializer.validated_data["itens"]
        )
        if not resultado:
            return Response(status=status.HTTP_204_NO_CONTENT)
        response = UsuarioConectaFormacaoSerializer(
            resultado,
            many=True,
        )
        return Response(response.data)


class FuncionariosPorCargoView(APIView):
    """Lista funcionários ativos por cargo."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Funcionários ativos por cargo",
        parameters=[
            OpenApiParameter("codigo_cargo", int, OpenApiParameter.PATH),
        ],
        responses={200: FuncionarioUESerializer(many=True)},
    )
    def get(self, request: Request, codigo_cargo: int) -> Response:
        """Lista funcionários ativos por cargo.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_cargo: Código do cargo consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        return Response(
            obter_ou_calcular(
                "p47",
                {"codigo_cargo": codigo_cargo},
                lambda: services.funcionarios_por_cargo(codigo_cargo),
            )
        )


class SupervisoresPorDreView(APIView):
    """Lista supervisores vinculados à DRE."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Supervisores por DRE",
        parameters=[
            OpenApiParameter("codigo_dre", str, OpenApiParameter.PATH),
        ],
        request=SupervisoresFiltroSerializer,
        responses={200: SupervisorSerializer(many=True), 400: dict},
    )
    def post(self, request: Request, codigo_dre: str) -> Response:
        """Lista supervisores vinculados à DRE.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_dre: Código EOL da DRE consultada.

        Returns:
            Resposta HTTP com os supervisores encontrados.
        """
        serializer = SupervisoresFiltroSerializer(
            data={"codigos_rfs": request.data or []}
        )
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(
            services.supervisores_por_dre(
                codigo_dre,
                serializer.validated_data["codigos_rfs"],
            )
        )


class SupervisoresDreConsolidadoView(APIView):
    """Lista supervisores da DRE."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Supervisores por DRE no consolidado",
        parameters=[
            OpenApiParameter("codigo_dre", str, OpenApiParameter.PATH),
        ],
        responses={200: SupervisorSerializer(many=True)},
    )
    def get(self, request: Request, codigo_dre: str) -> Response:
        """Lista supervisores da DRE.

        Args:
            request: Requisicao HTTP recebida pela API.
            codigo_dre: Codigo EOL da DRE consultada.

        Returns:
            Resposta HTTP com os supervisores encontrados.
        """
        return Response(services.supervisores_dres(codigo_dre))


class ContextoFuncionalSgpView(APIView):
    """Consulta o contexto funcional do SGP e da Sondagem."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Consultar contexto funcional do SGP",
        description=(
            "Por RF, reúne o cadastro atual, o histórico, as etapas do ano "
            "corrente e as turmas de todos os anos. Por CPF, retorna os "
            "contratos externos. Omita o filtro de funções para consultar "
            "todas as funções disponíveis."
        ),
        parameters=[ContextoFuncionalSgpFiltroSerializer],
        examples=[
            OpenApiExample(
                "Servidor", value="0012345", parameter_only=("login", "query")
            ),
            OpenApiExample(
                "Funcionário externo",
                value="00123456789",
                parameter_only=("login", "query"),
            ),
            OpenApiExample(
                "Duas funções",
                value=[1, 48],
                parameter_only=("cd_funcao_externa", "query"),
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=ContextoFuncionalSgpSerializer,
                description=(
                    "Cadastros ausentes são nulos. Coleções sem resultados "
                    "são listas vazias."
                ),
                examples=[
                    OpenApiExample(
                        "Consulta por CPF",
                        value={
                            "usuario_atual": None,
                            "usuario_historico": None,
                            "turmas_atribuidas": [],
                            "etapas_ensino": [],
                            "turmas_disponibilizadas": [],
                            "contratos_externos": [
                                {
                                    "pessoa_id": 42,
                                    "cpf": "00123456789",
                                    "nome": "Maria Silva",
                                    "ue_codigo": "000123",
                                    "funcao": 1,
                                    "dc_funcao_externo": "PROFESSOR",
                                    "dc_tipo_funcionario_externo": "EXTERNO",
                                    "tipo_ue": 2,
                                    "tipo_escola": 1,
                                }
                            ],
                        },
                    ),
                ],
            ),
            400: OpenApiResponse(description="Login ou filtro inválido."),
            403: OpenApiResponse(
                description="Chave de API ausente ou inválida."
            ),
            409: OpenApiResponse(
                description="RF associado a vários servidores."
            ),
        },
    )
    def get(self, request: Request) -> Response:
        """Reúne os dados do login em uma única resposta.

        Args:
            request: Login e filtro opcional de funções externas.

        Returns:
            Contexto do funcionário ou conflito de identificação.
        """
        entrada = ContextoFuncionalSgpFiltroSerializer(
            data=request.query_params
        )
        entrada.is_valid(raise_exception=True)
        try:
            dados = services.contexto_funcional_sgp(**entrada.validated_data)
        except ValueError as erro:
            return Response(
                {"detail": str(erro)}, status=status.HTTP_409_CONFLICT
            )
        return Response(ContextoFuncionalSgpSerializer(dados).data)


class ResumoFuncionarioExternoView(APIView):
    """Consulta o resumo cadastral de funcionários externos."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Consultar resumo cadastral por CPF",
        description=(
            "Consulta o cadastro externo por CPF, inclusive contratos "
            "encerrados. O campo Cargo identifica a função externa."
        ),
        parameters=[ResumoPorCpfFiltroSerializer],
        examples=[
            OpenApiExample(
                "CPF", value="00123456789", parameter_only=("cpf", "query")
            )
        ],
        responses={
            200: OpenApiResponse(
                response=ResumoFuncionarioExternoSerializer(many=True),
                description="Lista vazia quando não há contratos para o CPF.",
                examples=[
                    OpenApiExample(
                        "Funcionário externo",
                        value={
                            "Rf": None,
                            "Nome": "Maria Silva",
                            "Cpf": "00123456789",
                            "TipoEscola": 1,
                            "Cargo": 10,
                            "TipoUnidadeEducacao": 2,
                            "TipoLaudo": None,
                        },
                    )
                ],
            ),
            400: OpenApiResponse(description="CPF ausente ou inválido."),
            403: OpenApiResponse(
                description="Chave de API ausente ou inválida."
            ),
        },
    )
    def get(self, request: Request) -> Response:
        """Consulta os vínculos externos por CPF.

        Args:
            request: Requisição com o CPF no parâmetro de consulta.

        Returns:
            Lista de vínculos distintos do funcionário.
        """
        filtro = ResumoPorCpfFiltroSerializer(data=request.query_params)
        filtro.is_valid(raise_exception=True)
        dados = services.buscar_resumo_por_cpf(filtro.validated_data["cpf"])
        return Response(
            ResumoFuncionarioExternoSerializer(dados, many=True).data
        )


class FuncionarioExternoPorCpfView(APIView):
    """Retorna funcionário externo por CPF."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar funcionário externo por CPF",
        description=(
            "Retorna os contratos do funcionário se ele tiver pelo menos "
            "um contrato não cancelado, mesmo em outra unidade ou função."
        ),
        parameters=[
            OpenApiParameter("cpf", str, OpenApiParameter.PATH),
        ],
        responses={
            200: FuncionarioExternoCpfSerializer(many=True),
            204: None,
        },
    )
    def get(self, request: Request, cpf: str) -> Response:
        """Retorna funcionário externo por CPF.

        Args:
            request: Requisição HTTP recebida pela API.
            cpf: CPF do funcionário externo consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.funcionario_externo_por_cpf(cpf)
        if resultado is None:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(resultado)


class NomeCPFServidorView(APIView):
    """Retorna nome e CPF do servidor por registro funcional."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter nome e CPF do servidor por RF",
        parameters=[
            OpenApiParameter("registro_funcional", str, OpenApiParameter.PATH),
        ],
        responses={200: NomeCPFServidorSerializer, 204: None},
    )
    def get(self, request: Request, registro_funcional: str) -> Response:
        """Retorna nome e CPF do servidor por registro funcional.

        Args:
            request: Requisição HTTP recebida pela API.
            registro_funcional: Registro funcional do servidor consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.nome_cpf_servidor(registro_funcional)
        if resultado is None:
            return Response(status=status.HTTP_204_NO_CONTENT)
        return Response(resultado)


class NomeUsuarioEOLView(APIView):
    """Retorna nome usuario EOL do servidor."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter nome usuario EOL do servidor por RF",
        parameters=[
            OpenApiParameter("registro_funcional", str, OpenApiParameter.PATH),
        ],
        responses={200: str, 204: None},
    )
    def get(self, request: Request, registro_funcional: str) -> Response:
        """Retorna nome usuario EOL do servidor.

        Args:
            request: Requisição HTTP recebida pela API.
            registro_funcional: Registro funcional do servidor consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        nome = services.nome_servidor(registro_funcional)
        if nome is None:
            return Response(status=status.HTTP_204_NO_CONTENT)
        from django.http import HttpResponse

        return HttpResponse(nome, content_type="text/plain")


class ServidorAtivoView(APIView):
    """Verifica se o servidor está ativo."""

    @extend_schema(
        tags=_TAG_ACESSO,
        summary="Verificar se servidor está ativo",
        parameters=[
            OpenApiParameter("registro_funcional", str, OpenApiParameter.PATH),
        ],
        responses={200: bool},
    )
    def get(self, request: Request, registro_funcional: str) -> Response:
        """Verifica se o servidor está ativo.

        Args:
            request: Requisição HTTP recebida pela API.
            registro_funcional: Registro funcional do servidor consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        return Response(services.servidor_ativo(registro_funcional))


class DreUeAtribuicaoCargoView(APIView):
    """Retorna unidade do funcionário por cargo."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Obter DRE/UE do funcionário por cargo específico",
        parameters=[
            OpenApiParameter("registro_funcional", str, OpenApiParameter.PATH),
            OpenApiParameter("codigo_cargo", int, OpenApiParameter.PATH),
        ],
        responses={200: DreUeCargoSerializer(many=True)},
    )
    def get(
        self,
        request: Request,
        registro_funcional: str,
        codigo_cargo: int,
    ) -> Response:
        """Retorna unidade do funcionário por cargo.

        Args:
            request: Requisição HTTP recebida pela API.
            registro_funcional: Registro funcional do servidor consultado.
            codigo_cargo: Código do cargo usado para localizar a atribuição.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        resultado = services.dre_ue_cargo(registro_funcional, codigo_cargo)
        if resultado is None:
            return Response([])
        return Response(resultado)


class UsuariosSGPView(APIView):
    """Lista usuários SGP por perfil."""

    @extend_schema(
        tags=_TAG_PERFIL,
        summary="Buscar usuários SGP por perfil",
        parameters=[
            OpenApiParameter("id_perfil", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "codigo_dre", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "codigo_ue", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "codigo_rf", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "nome_servidor", str, OpenApiParameter.QUERY, required=False
            ),
        ],
        responses={200: UsuarioSGPSerializer(many=True), 400: dict},
    )
    def get(self, request: Request, id_perfil: str) -> Response:
        """Lista usuários SGP por perfil.

        Args:
            request: Requisição HTTP recebida pela API.
            id_perfil: Identificador do perfil SGP usado na consulta.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = UsuariosSGPFiltroSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(status=status.HTTP_400_BAD_REQUEST)
        filtros = serializer.validated_data
        codigo_dre = filtros["codigo_dre"]
        codigo_rf = filtros["codigo_rf"]
        if services.perfil_placeholder_invalido(id_perfil) and not codigo_rf:
            mensagem = (
                services.MENSAGEM_ERRO_LEGADO
                if codigo_dre
                else services.MENSAGEM_ERRO_PERFIL_SEM_DRE_RF
            )
            return Response(mensagem, status=status.HTTP_400_BAD_REQUEST)

        resultado = services.usuarios_sgp_por_perfil(
            id_perfil,
            codigo_dre=codigo_dre,
            codigo_ue=filtros["codigo_ue"],
            codigo_rf=codigo_rf,
            nome_servidor=filtros["nome_servidor"],
        )
        return Response(resultado)


class FuncionariosSGPDreView(APIView):
    """Lista funcionários SGP por DRE e perfil."""

    @extend_schema(
        tags=_TAG_PERFIL,
        summary="Buscar funcionários SGP por DRE e perfil",
        parameters=[
            OpenApiParameter("id_perfil", str, OpenApiParameter.PATH),
            OpenApiParameter("codigo_dre", str, OpenApiParameter.PATH),
            OpenApiParameter(
                "codigo_ue", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "codigo_rf", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "nome_servidor", str, OpenApiParameter.QUERY, required=False
            ),
            OpenApiParameter(
                "codigo_funcao_atividade",
                int,
                OpenApiParameter.QUERY,
                required=False,
            ),
        ],
        responses={200: UsuarioSGPSerializer(many=True), 400: dict},
    )
    def get(
        self, request: Request, id_perfil: str, codigo_dre: str
    ) -> Response:
        """Lista funcionários SGP por DRE e perfil.

        Args:
            request: Requisição HTTP recebida pela API.
            id_perfil: Identificador do perfil SGP usado na consulta.
            codigo_dre: Código EOL da DRE usada para filtrar funcionários.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        if services.perfil_placeholder_invalido(id_perfil):
            return Response(
                services.MENSAGEM_ERRO_LEGADO,
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = FuncionariosSGPDreFiltroSerializer(
            data=request.query_params
        )
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )
        filtros = serializer.validated_data
        resultado = services.funcionarios_sgp_dre(
            id_perfil,
            codigo_dre,
            codigo_ue=filtros["codigo_ue"],
            codigo_rf=filtros["codigo_rf"],
            nome_servidor=filtros["nome_servidor"],
            codigo_funcao_atividade=filtros["codigo_funcao_atividade"],
        )
        return Response(resultado)


class FuncionariosPorUnidadePerfisView(APIView):
    """Lista funcionarios de unidade por perfis de sistema."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar funcionarios de unidade por perfis",
        parameters=[
            OpenApiParameter("codigo_dre_ue", str, OpenApiParameter.PATH),
        ],
        request=list[str],
        responses={
            200: FuncionarioPerfilSerializer(many=True),
        },
    )
    def post(self, request: Request, codigo_dre_ue: str) -> Response:
        """Lista funcionarios de unidade por perfis de sistema."""
        serializer = ListaTextoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resultado = services.funcionarios_por_unidade_perfis(
            codigo_dre_ue,
            serializer.validated_data["itens"],
        )
        return Response(resultado)


class FuncionariosAdminsSmeView(APIView):
    """Lista logins de administradores SME por perfis."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar administradores SME por perfis",
        request=list[str],
        responses={200: list[str]},
    )
    def post(self, request: Request) -> Response:
        """Lista logins de administradores SME por perfis."""
        serializer = ListaTextoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        resultado = services.logins_admins_sme_por_perfis(
            serializer.validated_data["itens"],
        )
        return Response(resultado)


class DadosSigpaeView(APIView):
    """Retorna dados de funcionario para o SIGPAE."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar dados SIGPAE por RF",
        parameters=[
            OpenApiParameter("codigo_rf", str, OpenApiParameter.PATH),
        ],
        responses={200: DadosSigpaeSerializer, "default": str},
    )
    def get(self, request: Request, codigo_rf: str) -> Response:
        """Retorna dados de funcionario para o SIGPAE."""
        resultado = services.dados_sigpae(codigo_rf)
        if resultado is None:
            response = Response(
                services.MENSAGEM_SIGPAE_SEM_DADOS,
                status=status.HTTP_400_BAD_REQUEST,
            )
            response.status_code = 601
            return response
        return Response(resultado)


class AcessoSondagemView(APIView):
    """Verifica se o professor tem acesso à sondagem."""

    @extend_schema(
        tags=_TAG_ACESSO,
        summary="Verificar se professor tem acesso à sondagem",
        parameters=[
            OpenApiParameter("codigo_rf", str, OpenApiParameter.PATH),
        ],
        responses={200: bool},
    )
    def get(self, request: Request, codigo_rf: str) -> Response:
        """Verifica se o professor tem acesso à sondagem.

        Args:
            request: Requisição HTTP recebida pela API.
            codigo_rf: Registro funcional do professor ou servidor consultado.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        return Response(services.acesso_sondagem(codigo_rf))


class BuscarPorListaRFView(APIView):
    """Lista resumos de funcionários por registros funcionais."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar resumo de funcionários por lista de RF",
        request=list[str],
        responses={200: ResumoFuncionarioSerializer(many=True)},
    )
    def post(self, request: Request) -> Response:
        """Lista resumos de funcionários por registros funcionais.

        Args:
            request: Requisição HTTP recebida pela API.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = ListaTextoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            services.buscar_por_lista_rf(serializer.validated_data["itens"])
        )


class BuscarPorListaLoginView(APIView):
    """Lista resumos de funcionários por logins."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar resumo de funcionários por lista de login",
        request=list[str],
        responses={200: ResumoFuncionarioSerializer(many=True)},
    )
    def post(self, request: Request) -> Response:
        """Lista resumos de funcionários por logins.

        Args:
            request: Requisição HTTP recebida pela API.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = ListaTextoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            services.buscar_por_lista_login(serializer.validated_data["itens"])
        )


class BuscarFuncionariosView(APIView):
    """Lista funcionários por filtros básicos."""

    @extend_schema(
        tags=_TAG_FUNC,
        summary="Buscar funcionários por filtros básicos",
        request=dict,
        responses={200: ResumoFuncionarioSerializer(many=True)},
    )
    def post(self, request: Request) -> Response:
        """Lista funcionários por filtros básicos.

        Args:
            request: Requisição HTTP recebida pela API.

        Returns:
            Resposta HTTP com o resultado da operação.
        """
        serializer = BuscarFuncionariosFiltroSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            services.buscar_funcionarios(serializer.validated_data)
        )
