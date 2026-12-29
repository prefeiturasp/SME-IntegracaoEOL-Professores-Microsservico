# Contexto funcional do SGP

`GET /api/v1/funcionarios/contexto-funcional-sgp/?login=0012345` reúne os
dados usados pelo SGP e pela Sondagem em uma chamada. O consumidor usa os dados para decidir quais
perfis conceder. A consulta não concede acesso.

## Identificação

Informe o RF com até sete dígitos, preservando os zeros à esquerda, ou
o CPF do funcionário externo com onze dígitos sem pontuação.

## Composição da resposta

| Campo | Consulta por RF | Consulta por CPF |
|---|---|---|
| `usuario_atual` | Cadastro e vínculos atuais | `null` |
| `usuario_historico` | Cadastro para turmas anteriores, mesmo sem nomeação vigente | `null` |
| `turmas_atribuidas` | Atribuições de todos os anos | `[]` |
| `etapas_ensino` | Etapas distintas do ano corrente | `[]` |
| `turmas_disponibilizadas` | Turmas disponibilizadas de todos os anos | `[]` |
| `contratos_externos` | `[]` | Contratos externos ativos |

Cada campo segue o formato da consulta individual correspondente.
A resposta é `200` mesmo sem resultados. Cadastros ausentes usam `null`
e coleções vazias usam `[]`, inclusive quando a consulta individual retorna
`204`. Um RF associado a mais de um código de servidor resulta em `409`.

## Funções externas

Por CPF, informe as funções aceitas pelo sistema repetindo o parâmetro
`cd_funcao_externa`. Por exemplo,
`?login=00123456789&cd_funcao_externa=1&cd_funcao_externa=48`.
Sem esse filtro, a consulta inclui todas as funções com código positivo.
Um filtro de função com RF ou um login inválido resulta em `400`.

## Consultas relacionadas

- [Cadastro atual e histórico](servidores.md)
- [Turmas e etapas de ensino](turmas.md)
- [Contratos externos e resumo por CPF](externos.md)
