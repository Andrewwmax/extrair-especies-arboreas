# Spec 03: Georreferenciamento de Imagem

## Propósito
Transformar o `MapRegion` amontoado em pixels literais do computador para coordenadas espaciais, fazendo uso de correspondências ("Control Points" geométricos).

## Fluxo de Dados e Comportamento
1. Uma vez isolado o mapa (`MapRegion` extraído com resiliência no `ImageJob`), a imagem sofre uma análise cruzada.
2. Identifica marcos geográficos internos predefinidos da Região Operacional (ex: Formato limítrofe continental, linha do equador se houver gradeada, etc.).
3. Computa e modela a matriz geométrica que calcula o quanto vale x,y em lat/long no Sistema Principal.
4. Anota também o nível computado de imprecisão da matriz de transformação de distorção ("Geometric Extent Confidence"), para depois expor ele na formatação do salvamento do arquivo (ex: indicando sua precisão para curadoria).

## Modelagem de Domínio

### `Entity: GeoreferencedRasterExtent`
- `crs_projection`: String provida via Contexto de Base (`EPSG:4326`)
- `affine_transformation_matrix`: Lista geométrica base de translação/escala para pixel->coordenada.
- `confidence_accuracy`: Float (Porcentagem de confiança ou erro calculado na aderência geométrica).

### `API / Contrato do Serviço`
- **Method `CalculateSpatialMatrix`**
  - **In:** `ImageJob`
  - **Out:** `ImageJob` englobando `GeoreferencedRasterExtent` que possibilita transição de pixel a CRS espacial autêntico para a próxima etapa.
