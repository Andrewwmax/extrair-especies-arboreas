# Issue 006: Serviço de Exportação GeoSpatial (GIS Exporter)

## Descrição
O objetivo aqui é purgar os artefatos calculados de forma efêmera no pipeline da RAM para o Storage do usuário, criando arquivos perfeitamente legíveis para Softwares de mercado OGC como QGIS usando os dados estáticos do array final. (Spec 05 SDD).

## Escopo
Criar `src/services/export_gis_service.py`:
1. Recebe Job que tem Status em `OCCURRENCES_DETECTED`. (ignora falhas).
2. Aglutina todos os `OccurrenceFeature` em memória, extrai tanto a representação Point quanto a Polygon.
3. Transforma na biblioteca tabular (ex: formatando para ser engolido pelo GeoPandas `gpd.GeoDataFrame`).
4. Atribui a projeção `.set_crs(Job.georef_extent.crs_projection)`.
5. Puxa do `filename` original e do metadado de de confinaça de referenciamento para forjar o nome do destino.
6. Grava do DF no disco nas versões `filenameXXX.gpkg` e `filenameXXX.geojson`.
7. Conclui com Status `EXPORTED` emitindo log verde.

## Dependências
- `geopandas` ou `fiona`.
- Dados garantidos do pipeline sequencial das Issues anteriores.

## Critérios de Aceite
- Deve ser possível recriar os arquivos abertos no QGIS, onde os buffers são uma Layer Multipoligonal e as ocorrências em um Layer de pontos (Ou gravadas juntas caso formatado GeoJson unificado com type diferenciado). 
- Teste mock injeta Array puro Geopandas de ocorrências via Pydantic e acerta os asserts contra filesystem virtual.

## Cenários de Falha e Mitigação
- "File já existe" durante um re-run do Batch: Tratar dinamicamente escrevendo override `mode='w'` explícito para facilitar ciclos infinitos do analista corringindo a batch da pasta.
