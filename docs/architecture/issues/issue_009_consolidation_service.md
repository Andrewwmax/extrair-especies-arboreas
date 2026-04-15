# Issue 009: Volume Consolidation Service & Schema Expansion

## Relacionados
- Base: [Spec 06](../sdd_specs/spec_06_consolidation.md)

## Descrição Algorítmica Global
A geração de arquivos unitários por mapa de ocorrência resulta em pulverização de artefatos num volume excessivo e falta de preenchimento tabular com as necessidades da base de dados Arbórea original.
Deve-se desenhar e cobrir as funções estritas responsáveis por unir e modelar um banco integrado.

## Checkbox TDD & Casos
- [ ] O Serviço deve ser capaz de reconhecer os `vol_X` por meio de regex/patterns e agrupar paths listados do diretório.
- [ ] O Serviço deve compilar um único arquivo GIS contendo múltiplos pontos de todas as árvores lidas.
- [ ] O arquivo mestre de gravação deve ser ejetado contendo, ativamente, as colunas string `porte_e_altura`, `formato_da_copa`, `sistema_radicular`, `permanencia_das_folhas`, `ritmo_de_desenvolvimento`, `contem_bifurcacao_altura`, `floracao_periodo_e_cor`, `frutificacao_tamanho`, `toxicidade_periculosidade` e `species_database_source`.
- [ ] Validação na Integração: Deve-se ligar o construtor desta feature ao final do script de Entrypoint do `main.py` de forma a injetar automação logo após as threads retornarem do Batch Orquestrado.
