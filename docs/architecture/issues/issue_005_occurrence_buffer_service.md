# Issue 005: Serviço de Extração de Ocorrência e Buffer

## Descrição
Encontra marcações literais na imagem, as converte usando o Transform Afim (Spec 04) e plota os envólucros poligonais em memória, gerando as Entidades Espaciais da Flora do pipeline (Spec 04 SDD).

## Escopo
Criar `src/services/occurrence_extraction_service.py`:
1. Consome iterável apenas nos Jobs com status `GEOREFERENCED`.
2. Faz varredura na matriz de `Job.map_region.image_matrix_cropped` usando color mask (HSB masking para verde ou formas escuras específicas de círculos).
3. Cada centroide de bounding_box dessas micromarcações é o index (Pixel X, Pixel Y).
4. Submete o par X/Y para função dot product pela matriz afim extraída pela Issue 4. Resulta no (Lon, Lat).
5. Cria object buffer usando `shapely.geometry.Point.buffer(radius)` valendo-se do parâmetro passado via injeção.
6. Instancia lista de `OccurrenceFeature`, anexando no próprio objeto em cache e mudando status para `OCCURRENCES_DETECTED`.

## Dependências
- `shapely` nas bibliotecas de dependência de build.
- **Issue 004**, consumindo ativamente o Raster Extent originado, validado como float de coordenadas no BaseModel (Issue 001).

## Critérios de Aceite
- Caso as máscaras não disparem threshold visuais (achou 0 plantas), dar log de Warning "Mapa analisado porém zero pontos localizados" mas não setar error crítico, o arquivo prossegue válido porém com Output Zero.
- Garantir que Buffer gere no mínimo 8 pontos nodais por raio como aproximação geométrica por performance se shapely fizer overhead exagerado.

## Cenários de Falha e Mitigação
- Buffer gerado pode romper a linha de fronteira ou cruzar oceano: Nesse ponto foca-se na topologia literal circular (SDD simples). Mitigar cruzamento em água seria Feature "Clip" e fica para V2 out-of-scope.
