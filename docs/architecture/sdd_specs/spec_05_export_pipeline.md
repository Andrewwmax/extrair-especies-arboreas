# Spec 05: Exportação e Formatação de GIS Layers

## Propósito
Fechar a orquestração do processamento do batch providenciando a serialização final das feições detectadas. Embala tudo nos padrões maduros do Open Geospatial Consortium (GeoPackage) e em formatos portáveis diretos (GeoJSON).

## Fluxo de Dados e Comportamento
1. Consome o `ImageJob` que alcança o fim do pipeline ileso (status que garante que não houve marcações abortivas com `FAILED` em nenhuma das frentes algorítmicas computacionais).
2. Agrega um grafo em memória (Layer Features) englobando todas as listagens de `OccurrenceFeature` extraídas - resguardando exclusivamente sua geometria nativa pontual (`Point`).
3. Utiliza a informação advinda de `GeoreferencedRasterExtent.confidence_accuracy` (da Etapa 3) para montar um indicador da certeza do robô sobre a validade visual posicional da calibração que resultou naquele mapa.
4. Estrutura o nome de arquivo na convenção combinando o ID derivado da espécie com a precisão (Exemplo base: `<prefixo_ou_id>_acc_<confianca>.gpkg`).
5. Realiza I/O em disco nos 2 formatos, garantindo o CRS embutido em ambos metadados de saída do lote computado.

## Modelagem de Domínio

### `Entity: GISDataset`
- `features`: Conjunto genérico final que converte os domínios base em dicionários que drivers de geometria entendem em Python genérico.
- `projection_crs_string`: Referencial explícito extraído de `.ENV` que fará o binding.

### `API / Contrato do Serviço`
- **Method `FlushImageResultToDisk`**
  - **In:** `ImageJob` (Validado e Completo)
  - **Out:** Dispara IO do Sistema via serialização para o file system local, não bloqueando a CLI. Finaliza aquela imagem transicionando o job iterativo para `COMPLETED` e esvaziando o pool de memória para continuar o iterador.
