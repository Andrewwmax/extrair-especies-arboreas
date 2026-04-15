# Issue 001: Modelos de Domínio e Job (Pydantic BaseModel)

## Descrição
Com base na arquitetura SDD e orientada a Domain-Driven Design (DDD), precisamos da fundação do sistema: os modelos de dados que trafegarão pelas etapas do pipeline. Esta issue foca na criação estrita de schemas de dados de memória.

## Escopo
Criar o módulo de modelos estruturais em `src/domain/models.py`.

### Entidades a serem criadas
1. `PageImage`: Representa a imagem base, com atributos `filepath` (str), `filename` (str) e `image_matrix` (Any/ndarray).
2. `MapRegion`: Representa o mapa cortado, atributos `image_matrix_cropped` (Any/ndarray), `width_pixels` (int), `height_pixels` (int) e `bounding_box` (tuple x1,y1,x2,y2).
3. `GeoreferencedRasterExtent`: Matriz espacial contendo `crs_projection` (str), `affine_transformation_matrix` (tuple/list) e `confidence_accuracy` (float).
4. `GeoPoint`: Valor base contendo `latitude` (float) e `longitude` (float).
5. `BufferPolygon`: Representação da geometria do buffer possuindo lista de coordenadas/vértices (ex: dict ou shapely/geojson object) e `radius_applied` (float).
6. `OccurrenceFeature`: Ocorrência extraída com `center_point` (GeoPoint) e `influence_area` (BufferPolygon).
7. E a entidade principal **`ImageJob`**: Um estado contendo:
   - `id`: UUID.
   - `page`: PageImage (obrigatório na criação).
   - `status`: Enum (PENDING, MAP_EXTRACTED, GEOREFERENCED, OCCURRENCES_DETECTED, EXPORTED, FAILED).
   - `map_region`: Opcional (preenchido no passo 2).
   - `georef_extent`: Opcional (preenchido no passo 3).
   - `occurrences`: Lista opcional de OccurrenceFeature.
   - `errors`: Lista de strings acumulando o motivo da quebra caso status==FAILED.

## Dependências
- Nenhuma. Usa standard library Enum, Pathlib e Pydantic.

## Critérios de Aceite
- Classes implementadas usando Pydantic V2 para automação e segurança de tipos e validação automática.
- Todos os Enums de Status devidamente configurados e cobertos por testes de construtor base (TDD).
- Não haver dependência cíclica.

## Cenários de Falha e Mitigação
- Erros de validação de tipo. O pydantic mitigará dinamicamente instâncias não completas com exceções limpas antes de explodir nas libs pesadas de CV2.
