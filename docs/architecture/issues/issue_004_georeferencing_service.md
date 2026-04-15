# Issue 004: Serviço de Georreferenciamento (Georeferencer)

## Descrição
A conversão fotográfica para Sistema de Informações Geográficas exige que encontremos as relações matemáticas do pixels isolados em map da Spec 03 traduzidos para pontos na Terra de um CRS Oficial (Spec 03 SDD).

## Escopo
Criar módulo em `src/services/georeferencing_service.py`. Funciona consumindo o `ImageJob`:
1. Verifica se job tem `status == MAP_EXTRACTED` ou ignora.
2. Analisa a imagem guardada no campo `ImageJob.map_region.image_matrix_cropped`.
3. *Implementação Técnica a Desbravar:* Realizar OCR simples nos eixos, procurar linhas de grade via Hough Transforms, ou usar Feature matching de um shape "Brasil/Geral" salvo como baseline. O serviço gera a `affine_transformation_matrix` a partir dos "GCPs" (Ground Control Points) inferidos.
4. Gera estrutura `GeoreferencedRasterExtent`. O _confidence score_ provém da métrica interna do solver (ex: erro RMSE se existir em Ransac/etc).
5. Muda Status para `GEOREFERENCED`. 

## Dependências
- Instalar biblioteca matemática com suporte afim como `rasterio` ou similar no TDD core.
- **Issue 001** para as entidades.
- **Issue 003** indiretamente, pois assume mapa já cortado sem o texto da página externa que destruiria OCR ou edge/line matchers laterais.

## Critérios de Aceite
- Processar uma imagem mockada resultando na matriz com `crs_projection` default preenchida. 
- Modulação isolada com testes mockando o step da matriz.
- Tratar resiliência de fail: Quando impossível estabelecer correlações dos pontos matemáticos, lança log na própria image job de "Correlação de Pontos Falhou. Imagem ignorada.".

## Cenários de Falha e Mitigação
- Alta complexidade do OCR e grids distorcidos: A issue propõe fazer o pipeline e injetar de início um _Mock_ funcional ou baseline simplista (usar cantos extremos pre-atribuídos da região) para validar a esteira Batch. A robustez da modelagem de IA de feature match fará uso da estrutura robusta já pronta.
