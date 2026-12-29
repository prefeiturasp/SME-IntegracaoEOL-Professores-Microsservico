# Etapas de ensino e turmas do servidor

As três consultas leem a tabela `atribuicao_aula`, carregada pelo ETL, e
aplicam o indicador de elegibilidade de cada rota. O parâmetro de rota
`codigo_rf` recebe o registro funcional como texto, preservando zeros à
esquerda. O filtro de ano é opcional e aceita um inteiro maior ou igual a 1.
Quando omitido, a consulta abrange todos os anos disponíveis para o RF.

As três rotas exigem o cabeçalho `X-API-Key`.

| Status HTTP | Resposta |
| --- | --- |
| `200 OK` | Lista JSON com os registros encontrados. |
| `204 No Content` | Sem corpo quando a consulta não encontra registros. |
| `400 Bad Request` | Filtro de ano inválido. |
| `403 Forbidden` | Chave de API ausente ou inválida. |

## Etapas de ensino

A consulta `GET /api/v1/professores/{codigo_rf}/etapas-ensino/` usa o filtro
`ano_atribuicao`. Cada item contém apenas o campo inteiro `CD_ETAPA_ENSINO`.
Os códigos são distintos e aparecem em ordem crescente, mesmo quando a
consulta abrange vários anos.

## Turmas atribuídas

A consulta `GET /api/v1/professores/{codigo_rf}/turmas-atribuidas/` usa o
filtro `ano_atribuicao`. Cada item representa uma atribuição e contém
`CodigoTurma`, `NomeTurma`, `an_letivo`, `DataInicioAtribuicao`,
`DataFimAtribuicao`, `DataFimTurma`, `AnoAtribuicao`, `CodigoRF` e
`DisciplinaId`.

`an_letivo` e `AnoAtribuicao` coincidem nas atribuições selecionadas pelo
ETL. `DataFimAtribuicao` e `DataFimTurma` recebem o fim da turma. Os campos
de data e hora usam ISO 8601 e podem ser nulos, assim como `NomeTurma`.

## Turmas disponibilizadas

A consulta `GET /api/v1/professores/{codigo_rf}/turmas-disponibilizadas/`
usa o filtro `ano_letivo`, aplicado ao ano letivo da turma. A lista contém
itens distintos, ordenados por `AnoLetivo` e `Codigo`. Cada item inclui
`Ano`, `AnoLetivo`, `Codigo`, `Modalidade`, `CodigoModalidade`, `NomeTurma`
e `Semestre`. `Ano` representa o ano ou a série da turma e pode ser nulo,
assim como `Modalidade` e `NomeTurma`.
