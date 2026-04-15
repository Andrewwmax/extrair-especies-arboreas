# Spec 04: Detecção de Ocorrências e Bufferização

## Propósito
Fase algorítmica especializada para descobrir esferas e formatos pontuais (geralmente verdes ou escuros na litografia dos mapas do dataset) que simbolizem registro botânico de espécie em solo. Transforma o achado nativo pixelizado em coordenadas de Latitude/Longitude valendo-se do cálculo geofísico preestabelecido na fase anterior e gera entidades de Ponto Geográfico no sistema.

## Fluxo de Dados e Comportamento
1. Para iterar os `ImageJob`s com estância georreferencial calculada e pronta, varre-se o `MapRegion`.
2. Segmentação de imagem: detecta formas ou contornos referentes à ocorrências com limite computacional adaptativo para focar apenas nas marcações predefinidas.
3. Obtém centroids (X,Y de pixels). Passa cada Centroide pela matriz matemática Afim resultante na `GeoreferencedRasterExtent`, convertendo-os ao CRS Oficial.
4. (Descontinuado) Calculava envólucro circular em volta deste ponto recém-descoberto. Etapa abolida: saída restrita ao Ponto Físico original X e Y exato.
5. Produz entidades compostas `OccurrenceFeatures` apontando os centros cartesianos. 

## Modelagem de Domínio

### `Value Object: GeoPoint`
- `latitude`: Number
- `longitude`: Number

### `Entity: OccurrenceFeature`
- `center_point`: `GeoPoint`

### `API / Contrato do Serviço`
- **Method `DetectOccasionalMarkers`**
  - **In:** `ImageJob` 
  - **Out:** `ImageJob` populado em sua nova coleção abstrata contendo as entidades de Occurrence originadas no recorte isolado.
