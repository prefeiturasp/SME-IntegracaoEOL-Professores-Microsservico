# Funcionários externos

## Resumo cadastral por CPF

`GET /api/v1/funcionarios/resumo/?cpf=00123456789` consulta funcionários
externos. Informe os 11 dígitos do CPF, preservando os zeros iniciais.
Sem contratos, a resposta é `200` com `[]`.

O resumo inclui contratos cancelados e com motivo de desligamento, sem
exigir uma lista de funções. Contratos com a mesma função, tipo de escola
e tipo de unidade aparecem uma única vez. O campo `Cargo` identifica a
função externa. `Rf` e `TipoLaudo` são nulos.

Para consultar servidores por RF, use o [resumo de servidores](servidores.md).

## Contratos externos ativos

A consulta `GET /api/v1/funcionarios/{cpf}/contratos-externos-ativos/`
retorna contratos da pessoa nas funções externas informadas em
`cd_funcao_externa` e sem motivo de desligamento.

A consulta exige que a pessoa tenha pelo menos um contrato não cancelado,
mesmo em outra função ou unidade. Esse critério também vale para a consulta
de funcionário externo por CPF e para as atribuições que usam o cadastro
da pessoa. Um contrato cancelado pode aparecer se a pessoa atender ao
critério e o contrato cumprir os demais filtros da consulta.
O resumo por CPF inclui também pessoas com todos os contratos cancelados.

Cada contrato gera um item com a identificação da pessoa, tipo de unidade educacional (`tipo_ue`),
tipo de escola (`tipo_escola`), unidade educacional, função e as descrições `dc_funcao_externo` e
`dc_tipo_funcionario_externo`. As descrições podem ser nulas. Uma mesma função pode
aparecer em mais de um contrato. Sem contratos elegíveis, a consulta retorna uma lista vazia.
