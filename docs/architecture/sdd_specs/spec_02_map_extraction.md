# Spec 02: Extração de Mapa (Segmentação Visual)

## Propósito
Analisar a imagem oriunda da importação inicial e isolar matematicamente a porção da cena onde reside a cartografia visível. É uma operação fundamental para omitir legendas ou marcadores de texto periféricos.

## Fluxo de Dados e Comportamento
1. O Módulo é invocado consumindo o contexto do `ImageJob`.
2. Interpola a matriz gráfica buscando delimitadores topológicos explícitos ou implicitamente conhecidos (ex: bordas poligonais desenhadas e pixels representativos das matizes do Brasil para gerar um candidate score).
3. Transforma a observação em um limitador físico (`BoundingBox`).
4. Recorta virtualmente a cena. O estado da cena ganha o anexo de `MapRegion`.
5. Em casos de incerteza excessiva, lança exceção com log local ("Métrica de corte do Crop Box abaixo de confiabilidade mínima"), transiciona `ImageJob.status = FAILED` e resguarda o lote de ser corrompido globalmente.

## Modelagem de Domínio

### `Entity: MapRegion`
- `image_matrix_cropped`: Estrutura de dados de imagem com o foco puramente isolado no mapa
- `width_pixels`: número
- `height_pixels`: número
- `bounding_box_coordinates`: Tuple (xMin, yMin, xMax, yMax) originadas da foto base.

### `API / Contrato do Serviço`
- **Method `IsolateMapBoundaries`**
  - **In:** `ImageJob` (com restrição de já ter status compatível a Ingestion)
  - **Out:** `ImageJob` (Muta estado e anexa propriedade `map_region` no caso iterativo bem-sucedido).
