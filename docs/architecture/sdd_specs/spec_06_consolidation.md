# Spec 06: Consolidação Florestal e Agrupamento por Volume

## Propósito
Criar uma pipeline secundária executada estritamente como rotina de Pós-Processamento (executado após a finalização bem sucedida do lote inteiro do processamento primário da flora). Esta etapa recolhe dezenas ou centenas de mini-datasets isolados de Ocorrências (`.gpkg`), funde (merge) as geometrias orientadas pelo Livro/Volume histórico a que pertencem, e predefine os moldes do esquema tabular botânico para preenchimento científico analítico. 

## Fluxo de Dados e Comportamento
1. Faz *Scan* nos diretórios de output do módulo GIS atrás de ficheiros geopackage e faz agrupamento pelo Volume usando strings contidas dentro do `filename` original da extração de cada espécie.
2. Anexa todos os Geosets em um GDF único (GeoDataFrame).
3. Transpõe a nomenclatura nativa da árvore (o filename sem extensão) para que esse ID persista rastreável mesmo após o aglomerado de shapes.
4. Adiciona colunas nativas no banco com defaults de `NaN`, visando o enriquecimento manual/posterior em projetos taxonômicos integrados:
   - Porte Médio Arbóreo
   - Dimensões e Copas
   - Raízes
   - Fenologia Caducifólia
   - Tolerâncias e Perigos
5. Compila e subescreve arquivos robustos concentrados: Ex: `vol_1_consolidated.gpkg`.

## Modelagem de Domínio

### `Entity: UnifiedSpeciesRegistry`
O DataFrame em memória ganhará atrelamento rígido no esquema com as seguintes *Series*:
- `species_database_source` [Type: Text] (Para tracking)
- `porte_e_altura` [Type: Text]
- `formato_da_copa` [Type: Text]
- `sistema_radicular` [Type: Text]
- `permanencia_das_folhas` [Type: Text]
- `ritmo_de_desenvolvimento` [Type: Text]
- `contem_bifurcacao_altura` [Type: String]
- `floracao_periodo_e_cor` [Type: Text]
- `frutificacao_tamanho` [Type: Text]
- `toxicidade_periculosidade` [Type: Text]

### `API / Contrato do Serviço`
- **Method `ExecuteVolumeMerge`**
  - **In:** `output_directory` path mapeado pela CLI do comando.
  - **Out:** N (Total de Volumes Identificados) arquivos mestre unificados contendo colunas catalogadas em disco e deleção/arquivamento (opcional) das matrizes temporárias antigas.
