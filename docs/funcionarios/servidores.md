# Servidores e vínculos funcionais

As consultas usam `GET` com o prefixo `/api/v1/professores/servidores/` e
a chave de API no cabeçalho `X-API-Key`. Chave ausente ou inválida resulta em `403`.

| Caminho | Parâmetro | Retorno |
|---|---|---|
| `buscar-usuario-eol/` | `codigo_servidor`, `codigo_rf` ou `cpf` | Cadastro funcional atual, cargos, sobrepostos, funções e laudo |
| `buscar-usuario-eol/historico/` | `codigo_servidor` | Vínculos para turmas anteriores, inclusive cargos sem atribuição |
| `resumo/` | `codigo_rf` | Identificação, cargo, tipos de escola, unidade e laudo |
| `cargos-atividades/` | `codigo_rf` | Cargo, função, indicador de sobreposto, nomeação de origem e componente |

## Cadastro atual

Informe um único identificador. O RF conserva os zeros à esquerda e o CPF
deve ter 11 dígitos sem pontuação. Um CPF associado a mais de uma
identificação funcional ou um cadastro sem RF resulta em `409`.
O código de servidor zero retorna o cadastro sem vínculos.

A consulta considera nomeações sem término nem cancelamento. Para cada
nomeação, reúne as lotações não canceladas com término ausente ou a partir
de hoje, os sobrepostos vigentes e as funções elegíveis. Uma função sem
término deve estar sem cancelamento. Também entram funções com término
futuro. A unidade direta de tipo diferente de 3 e a referência de tipo 3
podem produzir duas linhas para a mesma função.

As aulas do ano letivo corrente sem cancelamento fornecem o componente
e a data de atribuição. O tipo de escola da atribuição tem prioridade
sobre o da lotação. Na ausência de data de atribuição, usa-se o início
da lotação e, em seguida, a data da designação. Um cargo sem aula permanece
no cadastro.

### Indicadores de cargo e laudo

- Os tipos de escola 1, 3, 4 e 16 identificam cargos do SGP.
- O tipo 2 ou o tipo 17 com unidade diferente de 3 identifica cargo de EMEI.
  O indicador do servidor considera cargos base e sobrepostos.
- Por nomeação, vale o laudo de maior identificador sem publicação de
  cessação. O tipo R indica readaptação e o tipo D indica afastamento
  definitivo.

## Cadastro de turmas anteriores

A consulta por `codigo_servidor` inclui nomeações encerradas e mantém o
cargo mesmo sem aula. As lotações e funções devem ter terminado a partir
de 2014 e antes da consulta. Para as funções, o cancelamento também
deve ser anterior à consulta. Os sobrepostos são os vigentes.

Entram aulas com data de atribuição desde 2014, inclusive do ano corrente.
Na ausência dessa data, usa-se o fim da lotação ou o término da função.
O histórico não informa CPF nem laudo.

## Resumo por RF

`resumo/` retorna combinações distintas de identificação, cargo, tipo de
escola, tipo de unidade e laudo. A consulta considera lotações e funções
sem término, sobrepostos elegíveis e aulas do ano corrente pela data de
atribuição. Aulas canceladas ou disponibilizadas ficam de fora.

O parâmetro `historico` tem padrão `false`. Com `true`, os vínculos
continuam atuais. O filtro mantém registros sem início de laudo ou com
laudo R sem cessação ou com cessação ainda não ultrapassada.

## Cargos e atividades por RF

`cargos-atividades/` identifica o cargo de origem, a função, o sobreposto e
o componente curricular por nomeação.

- Com `historico=false` (padrão), entram lotações e funções sem término,
  sobrepostos elegíveis e aulas do ano letivo corrente sem cancelamento
  ou disponibilização. Os tipos de escola aceitos são 1, 2, 3, 4, 16, 17,
  20, 28 e 31, além dos registros sem tipo de escola.
- Com `historico=true`, entram lotações encerradas e atribuições não
  canceladas de 2014 ao ano anterior. O resultado mantém o maior código
  de componente ativo por nomeação, cargo, função e indicador de sobreposto.
  Funções independentes ficam fora do histórico.

## Ausência de dados

As consultas individuais retornam `204` sem corpo. As listas retornam
`200` com `[]`. Parâmetros inválidos resultam em `400`.
