# Fluxo de Arquitetura em Lote (Batch Pipeline)

Pipeline executando cada Job dinamicamente desde a imagem em bruto até a entrega das geohashes do Geopackage.

```mermaid
sequenceDiagram
    participant CLI as CLI Entrypoint
    participant Orch as BatchOrchestrator
    participant IngS as IngestionService
    participant MapE as MapExtractorService
    participant GeoR as GeoreferencingService
    participant Occur as OccurrenceExtractionService
    participant ExpG as ExportGisService

    CLI->>Orch: Start Process(DirectoryPath)
    
    loop Para cada .jpg ou .png
        Orch->>IngS: Extract Image (Instantiate Job Model)
        IngS-->>Orch: Job(Status=IMAGE_LOADED)
        
        Orch->>MapE: process(Job)
        Note over MapE: Filtra ruido.<br>PolyDP Smooth.<br>Crop BBox central.
        MapE-->>Orch: Job(Status=MAP_EXTRACTED)
        
        Orch->>GeoR: process(Job)
        Note over GeoR: Lê arquivo .points do QGIS<br>Shift Dinâmico das escalas.<br>Roda: gdalwarp -order 2<br>Resulta Cartesiano perfeito.
        GeoR-->>Orch: Job(Status=GEOREFERENCED)
        
        Orch->>Occur: process(Job)
        Note over Occur: Detecção HSV Verde<br>Morphologia de limpeza<br>Distance Transform + Dilate Picos<br>Centroids Geográficos (Lon, Lat)
        Occur-->>Orch: Job(Status=OCCURRENCES_DETECTED)
        
        Orch->>ExpG: process(Job)
        Note over ExpG: Geopandas (Pontos/Buffers)<br>Geopackage .gpkg + geojson
        ExpG-->>Orch: Job(Status=EXPORTED)
    end
    
    Orch-->>CLI: Finished
```
