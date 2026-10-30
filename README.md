# Extração Geoespacial de Espécies Arbóreas

Este é um pipeline Batch de processamento de Visão Computacional de última geração feito em Python (OpenCV + GDAL + Rasterio) para extrair localizações precisas em massa de ocorrências biogeográficas de páginas escaneadas/fotografadas de mapas de livros nativos, exportando para bases GIS prontas para análise cientifica (GeoPackage e GeoJSON).

## 🧩 Arquitetura

O sistema opera um loop industrial por cada imagem em uma pasta, disparando sequêncialmente as etapas (Spec-Driven Design):

1. **Ingestão**: Carrega `.png`/`.jpg` brutos via PIL/OpenCV.
2. **Extração de Foco**: Usa `Ramer-Douglas-Peucker` (`cv2.approxPolyDP`) para isolar, limpar ruídos ("ticks") e dar Crop exclusivo no próprio retângulo do mapa central (ignorando bordas textuais dos livros).
3. **Georreferenciamento Dinâmico (Order 2 Poly)**: Carrega pontos manuais nativos do QGIS (`.points`), faz engenharia reversa do recorte para escalar o localizador nativo na página recém cortada, e utiliza `GDALWARP -order 2` via background C++ CLI para desentortar projeções esféricas/cartográficas da página de volta ao rigor topológico (EPSG:4326).
4. **Descoberta de Nós de Ocorrências**: Usa Transformações de Distância (Watershed-like via `cv2.distanceTransform`) e identificador de Picos Morfológicos Esféricos para separar "cachos" sobrepostos de manchas aglomeradas na imagem e identificar cirurgicamente as coordenadas cartesianas de cada ocorrência.
5. **GIS Exporter**: Embute geometria, metadados de raios circulares (`buffer=100km`) em instâncias Geopandas e materializa em formato `.gpkg`.

---

## 🔄 Fluxo de Processamento Ponta a Ponta (Input ao Output)

O diagrama abaixo ilustra o ciclo de vida completo de processamento de uma imagem pelo pipeline, desde a ingestão da imagem bruta e validação de schema, passando pela sanitização estrita de nomenclatura botânica (aceitando exclusivamente letras minúsculas e `_`), até a geração dos arquivos vetoriais GIS individuais e consolidados por volume.

### Diagrama Arquitetural: Exemplo com a Espécie *Carvalho-do-Cerrado*

```mermaid
flowchart TD
    classDef inputStyle fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#01579b;
    classDef sanitizeStyle fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#e65100;
    classDef coreStyle fill:#ede7f6,stroke:#512da8,stroke-width:2px,color:#311b92;
    classDef outputStyle fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#1b5e20;
    classDef consolidatedStyle fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f;

    subgraph S_INPUT ["1. Entrada (Input)"]
        RawImage["Imagem Original de Alta Resolução (1200 DPI)<br><b>carvalho-do-cerrado (Roupala Montana).png</b>"]:::inputStyle
        BatchInput["Contrato de Entrada (Pydantic V2)<br><b>BatchExecutionInput / PageImageInput</b>"]:::inputStyle
        RawImage --> BatchInput
    end

    subgraph S_SANITY ["2. Sanitização Estrita de Nomenclatura"]
        RawText["Nomenclatura Bruta:<br><i>'carvalho-do-cerrado (Roupala Montana)'</i>"]:::sanitizeStyle
        Sanitizer["<b>sanitize_nomenclature()</b><br>• Normalização Unicode NFKD (remove acentos)<br>• Somente lowercase [a-z]<br>• Underscore (_) como separador de palavras<br>• Remove números e símbolos"]:::sanitizeStyle
        CleanName["Nomenclatura Sanitizada:<br><b>carvalho_do_cerrado_roupala_montana</b>"]:::sanitizeStyle
        RawText --> Sanitizer --> CleanName
    end

    subgraph S_CORE ["3. Pipeline Central (ImageJob)"]
        Ingest["<b>IngestionService</b><br>Parse e Validação OpenCV"]:::coreStyle
        Extractor["<b>MapExtractorService</b><br>Detecção RDP e Crop Bounding Box"]:::coreStyle
        Georef["<b>GeoreferencingService</b><br>Transformação Polinomial com GCPs (EPSG:4326)"]:::coreStyle
        Occurrences["<b>OccurrenceExtractionService</b><br>Detecção Morfológica de Nós + Buffer (100 km)"]:::coreStyle

        Ingest --> Extractor --> Georef --> Occurrences
    end

    subgraph S_OUTPUT_UNIT ["4. Saída Unitária GIS"]
        JobOutput["Contrato de Saída do Job:<br><b>JobExecutionOutput</b>"]:::outputStyle
        GpkgFile["GeoPackage Individual:<br><b>carvalho_do_cerrado_roupala_montana_acc_0_95.gpkg</b>"]:::outputStyle
        GeoJsonFile["GeoJSON Individual:<br><b>carvalho_do_cerrado_roupala_montana_acc_0_95.geojson</b>"]:::outputStyle
        
        JobOutput --> GpkgFile
        JobOutput --> GeoJsonFile
    end

    subgraph S_CONSOLIDATION ["5. Consolidação Florestal por Volume"]
        Consolidator["<b>VolumeConsolidationService</b><br>Mesclagem espacial de todos os mapas do Volume"]:::consolidatedStyle
        ConsolidatedOutput["Contrato de Consolidação:<br><b>ConsolidatedVolumeOutput</b>"]:::consolidatedStyle
        MasterGpkg["GeoPackage Master do Livro:<br><b>vol_1_consolidated.gpkg</b><br><i>Coluna species_database_source sanitizada + colunas botânicas</i>"]:::consolidatedStyle

        Consolidator --> ConsolidatedOutput --> MasterGpkg
    end

    BatchInput --> Ingest
    CleanName -. Injeta nomenclatura sanitizada .-> Ingest
    CleanName -. Nomenclatura no artefato .-> JobOutput
    Occurrences --> JobOutput
    GpkgFile --> Consolidator
```

### Rastreamento Passo a Passo do Exemplo

| Etapa | Artefato / Dado de Entrada | Operação Realizada | Dado / Artefato de Saída |
| :--- | :--- | :--- | :--- |
| **1. Input** | `carvalho-do-cerrado (Roupala Montana).png` | Ingestão e validação via schema `PageImageInput` | Objeto `PageImage` com matriz OpenCV em memória |
| **2. Sanitização** | `"carvalho-do-cerrado (Roupala Montana)"` | `sanitize_nomenclature()`: remoção de acentos (`ç`, `ã`), pontuações e parênteses, conversão para minúsculas e espaços/hífens para `_` | `"carvalho_do_cerrado_roupala_montana"` |
| **3. Visão & Georef** | Imagem da página e arquivo `bases/gcps/vol_1.points` | Isolamento do mapa (RDP) e reprojeção polinomial para `EPSG:4326` | Raster corrigido com `confidence_accuracy: 0.95` |
| **4. Ocorrências** | Raster georreferenciado | Identificação de pontos de ocorrência botânica e aplicação de buffer circular ($100\text{ km}$) | Lista de feições com centróides $(lat, lon)$ e polígonos de influência |
| **5. Saída Unitária** | Feições + Nomenclatura sanitizada | Exportação vetorial via `ExportGisService` validada por `JobExecutionOutput` | • `carvalho_do_cerrado_roupala_montana_acc_0_95.gpkg`<br>• `carvalho_do_cerrado_roupala_montana_acc_0_95.geojson` |
| **6. Consolidação** | Mini-datasets de todas as espécies do Volume 1 | Fusão das geometrias via `VolumeConsolidationService` e aplicação do schema botânico | `vol_1_consolidated.gpkg` com coluna `species_database_source = "carvalho_do_cerrado_roupala_montana"` |

---

## 📋 Schemas de Validação de Entrada e Saída

O diretório [`src/schemas`](file://src/schemas) define contratos formais de dados para que sistemas externos possam integrar e consumir o pipeline com segurança de tipos:

* **Schemas Pydantic V2**:
  * `BatchExecutionInput` e `PageImageInput`: validação rigorosa dos parâmetros de entrada.
  * `JobExecutionOutput` e `ConsolidatedVolumeOutput`: formato de saída das etapas de exportação.
  * `OccurrenceRecordOutput`: estrutura tabular das ocorrências com atributos botânicos.
* **JSON Schemas Prontos para Interoperabilidade** ([`src/schemas/json_schemas`](file://src/schemas/json_schemas)):
  * Especificações no padrão **JSON Schema Draft 2020-12** geradas para consumo direto por serviços externos (Node.js, Go, Java, Web Frontends):
    * `batch_input_schema.json`
    * `single_image_input_schema.json`
    * `page_image_input_schema.json`
    * `job_output_schema.json`
    * `occurrence_record_schema.json`
    * `consolidated_volume_schema.json`
    * `batch_execution_summary_schema.json`

Para regenerar ou atualizar as especificações JSON Schema:
```bash
uv run python -m src.schemas.export_json_schemas
```

---



## 🛠️ Requisitos de Instalação

### 1. Dependências do Sistema (Linux)

Este projeto usa bibliotecas de alto rendimento do C++. Você precisará ter o utilitário nativo do GDAL instalado no sistema.

```bash
sudo apt-get update
sudo apt-get install -y gdal-bin libgdal-dev
```

### 2. Setup Python

Utilizamos gerenciamento rápido pelo `uv`.

```bash
uv sync
```

Você também pode configurar suas variáveis de ambiente:

```bash
cp .env.example .env
```

## 🚀 Executando o Extrator

### 🛠️ Pré-processamento e Preparação das Imagens

Antes de disparar o pipeline principal de georreferenciamento e detecção de ocorrências, os volumes dos livros devem ser preparados para que cada mapa esteja em alta resolução (PNG 1200 DPI) e nomeado de acordo com a sua respectiva espécie botânica.

A estrutura de scripts utilitários em [`src/scripts`](file://src/scripts) segue a seguinte sequência:

```
Livro Completo (.pdf)
       │
       ▼ [Etapa 1: Ghostscript CLI]
Páginas Individuais em PDF (sem perdas)
       │
       ▼ [Etapa 2: Seleção Manual / Filtragem]
Apenas Páginas que Contêm Mapas
       │
       ▼ [Etapa 3: converter_pdfs.py (Ghostscript 1200 DPI)]
Imagens PNG em Alta Resolução (1200 DPI)
       │
       ▼ [Etapa 4: rename_by_especimen_pair_pdf_png.py]
Pares PDF + PNG Renomeados com o Nome da Espécie
       │
       ▼ [Etapa 5: start-pipeline]
Extração Geoespacial GIS (GPKG / GeoJSON)
```

---

#### Passo 1: Extrair as páginas dos livros em PDFs individuais (`gs`)

Crie uma pasta de trabalho para cada volume (ex: `vol_1/`, `vol_2/`, etc.) e utilize o Ghostscript para fatiar o livro página a página sem qualquer perda de qualidade vetorial ou textual:

```bash
# Volume 1 (Atenção: o arquivo do Vol. 1 pode apresentar particularidades no OCR/renderização)
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=EAB_vol_1red_pagina_%03d.pdf Especies-Arboreas-Brasileiras-vol-1-Livro.pdf

# Volume 2
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=EAB_vol_2red_pagina_%03d.pdf Especies-Arboreas-Brasileiras-vol-2red.pdf

# Volume 3
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=EAB_vol_3red_pagina_%03d.pdf Especies-Arboreas-Brasileiras-vol-3red.pdf

# Volume 4
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=EAB_vol_4red_pagina_%03d.pdf Especies-Arboreas-Brasileiras-vol-4red.pdf

# Volume 5
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=EAB_vol_5red_pagina_%03d.pdf Especies-Arboreas-Brasileiras-vol-5red.pdf
```

---

#### Passo 2: Separar somente as páginas que contêm mapas

Nem todas as páginas dos livros contêm mapas biogeográficos. Separe os arquivos `.pdf` das páginas que contêm mapas dentro de uma subpasta dedicada de cada volume (por exemplo, `vol_X/Mapas/`).

> [!TIP]
> Caso queira inspecionar o conteúdo textual das páginas em lote para localizar seções de mapas ou legendas antes da seleção manual, você pode utilizar o utilitário auxiliar [`extract_pdf_pages_to_text.py`](file://src/scripts/extract_pdf_pages_to_text.py):
>
> ```bash
> uv run python src/scripts/extract_pdf_pages_to_text.py "Especies-Arboreas-Brasileiras-vol-1-Livro.pdf" -i 1 -f 100
> ```

---

#### Passo 3: Converter os PDFs dos mapas para PNG a 1200 DPI

Execute o script [`src/scripts/converter_pdfs.py`](file://src/scripts/converter_pdfs.py) apontando para a pasta onde estão os PDFs selecionados. Ele invocará o Ghostscript gerando imagens PNG em 24-bit (`png16m`) com suavização de texto/gráficos a 1200 DPI:

```bash
uv run python src/scripts/converter_pdfs.py \
  --input_dir "vol_5/Mapas" \
  --output_dir "vol_5/pngs_1200dpi" \
  --dpi 1200
```

Os arquivos de imagem serão gerados no padrão `<nome_base_pdf>_pag_%03d.png`.

---

#### Passo 4: Renomear pares (PDF e PNG) pelo nome do espécime

Para que as saídas do SIG (GeoPackage e GeoJSON) contenham a espécie botânica correta associada às geometrias, execute [`src/scripts/rename_by_especimen_pair_pdf_png.py`](file://src/scripts/rename_by_especimen_pair_pdf_png.py).

O script extrai o texto de cada PDF de mapa, identifica o padrão oficial (`"Mapa X. Locais identificados... de <espécie>"`) e renomeia automaticamente tanto o PDF quanto a sua imagem PNG correspondente:

```bash
# Caso PDFs e PNGs estejam na mesma pasta:
uv run python src/scripts/rename_by_especimen_pair_pdf_png.py --input_dir "vol_5/Mapas"

# Caso os PNGs estejam em pasta separada:
uv run python src/scripts/rename_by_especimen_pair_pdf_png.py \
  --input_dir "vol_5/Mapas" \
  --png_dir "vol_5/pngs_1200dpi"
```

Exemplo de renomeação:

- `EAB_vol_1red_pagina_133.pdf` $\rightarrow$ `carvalho-do-cerrado (Roupala Montana).pdf`
- `EAB_vol_1red_pagina_133_pag_001.png` $\rightarrow$ `carvalho-do-cerrado (Roupala Montana).png`

---

#### Passo 5: Execução do Pipeline Central Batch (Exemplo Real com o Volume 5)

Com as imagens em alta resolução preparadas e renomeadas, execute o pipeline indicando o diretório de imagens. 

> [!IMPORTANT]
> O identificador do volume (`vol_1`, `vol_2`, `vol_3`, `vol_4` ou `vol_5`) contido no caminho ou nome dos arquivos é detectado automaticamente para:
> 1. Carregar os Ground Control Points (GCPs) correspondentes em `bases/gcps/vol_5.points`.
> 2. Compilar os dados no GeoPackage consolidado final do volume (`vol_5_consolidated.gpkg`).

##### Comando Completo com Todos os Parâmetros:

```bash
uv run python src/main.py \
  --dir "especies-arboreas/5" \
  --radius 100 \
  --crs "EPSG:4326"
```

##### Detalhamento dos Parâmetros e Comentários:

* `--dir "especies-arboreas/5"` **(Obrigatório)**:
  * Caminho para a pasta que contém as imagens de páginas de mapas extraídas do Volume 5 (`.png` a 1200 DPI).
  * O sistema cria automaticamente uma subpasta `processed/` dentro deste diretório para armazenar todas as saídas.
* `--radius 100` **(Opcional - Padrão via `.ENV` ou `100.0`)**:
  * Raio em quilômetros ($100\text{ km}$) para a geração do buffer poligonal de influência biogeográfica ao redor de cada ponto detectado.
  * Pode ser ajustado conforme a densidade ecológica do estudo (ex: `--radius 50` para $50\text{ km}$ ou `--radius 200` para biomas mais amplos).
* `--crs "EPSG:4326"` **(Opcional - Padrão via `.ENV` ou `"EPSG:4326"`)**:
  * Sistema de Referência de Coordenadas cartográfico de saída (WGS 84 em coordenadas geográficas decimais `Latitude/Longitude`).
  * Assegura compatibilidade direta com o QGIS, ArcGIS e padrões GeoJSON/GeoPackage da OGC.

---

##### Exemplo de Log de Execução no Terminal:

```text
[INFO] FloraBatch - Iniciando processamento na raiz especies-arboreas/5 com Raio=100.0 e CRS=EPSG:4326
[INFO] FloraBatch - Iniciando lote de extracao na pasta: especies-arboreas/5
[INFO] FloraBatch - Iniciando processamento em pool paralelo com 8 threads...
[INFO] FloraBatch - [Enfileirando] pau-d’arco-amarelo (Handroanthus serratifolius)_vol_5.png...
[INFO] FloraBatch - [Enfileirando] sangra-d’água (Croton urucurana)_vol_5.png...
[INFO] FloraBatch - [Enfileirando] castanha-da-amazônia (Bertholletia excelsa)_vol_5.png...
...
[INFO] FloraBatch -   -> SUCESSO: pau-d’arco-amarelo exportada (pau_d_arco_amarelo_handroanthus_serratifolius_vol_acc_0_98.gpkg).
[INFO] FloraBatch -   -> SUCESSO: sangra-d’água exportada (sangra_d_agua_croton_urucurana_vol_acc_0_97.gpkg).
[INFO] FloraBatch - Lote finalizado.
[INFO] FloraBatch - Etapa primaria terminada. Convocando servico de consolidação de metadados botânicos...
[INFO] FloraBatch - Mesclando geometrias do bloco: vol_5...
[INFO] FloraBatch - Sucesso: vol_5_consolidated.gpkg salvo com 412 ocorrências.
[INFO] FloraBatch - Batch CLI Finalizada totalmente.
```

##### Artefatos Gerados em `especies-arboreas/5/processed/`:

Após o término da execução, o diretório de saída conterá:

```text
especies-arboreas/5/processed/
├── # 1. Arquivos Unitários GIS por Espécie (com nomenclatura estritamente sanitizada):
├── pau_d_arco_amarelo_handroanthus_serratifolius_vol_acc_0_98.gpkg
├── pau_d_arco_amarelo_handroanthus_serratifolius_vol_acc_0_98.geojson
├── sangra_d_agua_croton_urucurana_vol_acc_0_97.gpkg
├── sangra_d_agua_croton_urucurana_vol_acc_0_97.geojson
├── castanha_da_amazonia_bertholletia_excelsa_vol_acc_0_96.gpkg
├── castanha_da_amazonia_bertholletia_excelsa_vol_acc_0_96.geojson
├── ...
│
└── # 2. Dataset Master Consolidado do Volume 5 (com tabela botânica e coluna species_database_source):
    └── vol_5_consolidated.gpkg
```


### Modo Inspeção (Visual Debug Pipeline)

Durante o processamento computacional da Detecção, para entender distorções em mapas complexos, o script gera automaticamente artefatos passo-a-passo (Calor de Feijões de Ocorrência, Máscaras de Picos matemáticos, Overlay de cruzamento vermelho) na pasta:
`bases/debug_occurrences/`.

## 🧪 Testes

Com cobertura ampla baseada em TDD (Test-Driven Development), para rodar localmente a suíte de validação:

```bash
uv run pytest
```

---

## 📚 Referências Bibliográficas

Os mapas processados por este pipeline são oriundos das seguintes obras botânicas fundamentais:

- **Autor Principal**: Paulo Ernani Ramalho Carvalho (*Espécies Arbóreas Brasileiras*, Volumes 1 a 5, Embrapa).
- **Referência Simbólica**: Harri Lorenzi (*Árvores Brasileiras*, Instituto Plantarum).

```bibtex
@article{carvalho2003especies,
    title   = {Espécies arbóreas brasileiras},
    author  = {Carvalho, Paulo Ernani Ramalho},
    year    = {2003},
    journal = {Embrapa Informação Tecnológica},
    pages   = {1039},
    version = {1},
    isbn    = {85-7383-167-7},
    url     = {https://www.embrapa.br/web/florestas/publicacoes/especies-arboreas-brasileiras},
    urldate = {2025-10-25}
}

@article{carvalho2006especies,
    title   = {Espécies arbóreas brasileiras},
    author  = {Carvalho, Paulo Ernani Ramalho},
    year    = {2006},
    journal = {Embrapa Informação Tecnológica},
    pages   = {629},
    version = {2},
    isbn    = {85-7383-373-4},
    url     = {https://www.embrapa.br/web/florestas/publicacoes/especies-arboreas-brasileiras},
    urldate = {2025-10-25}
}

@article{carvalho2008especies,
    title   = {Espécies arbóreas brasileiras},
    author  = {Carvalho, Paulo Ernani Ramalho},
    year    = {2008},
    journal = {Embrapa Informação Tecnológica},
    pages   = {593},
    version = {3},
    isbn    = {978-85-7383-429-1},
    url     = {https://www.embrapa.br/web/florestas/publicacoes/especies-arboreas-brasileiras},
    urldate = {2025-10-25}
}

@article{carvalho2010especies,
    title   = {Espécies arbóreas brasileiras},
    author  = {Carvalho, Paulo Ernani Ramalho},
    year    = {2010},
    journal = {Embrapa Informação Tecnológica},
    pages   = {644},
    version = {4},
    isbn    = {978-85-7383-487-1},
    url     = {https://www.embrapa.br/web/florestas/publicacoes/especies-arboreas-brasileiras},
    urldate = {2025-10-25}
}

@article{carvalho2014especies,
    title   = {Espécies arbóreas brasileiras},
    author  = {Carvalho, Paulo Ernani Ramalho},
    year    = {2014},
    journal = {Embrapa},
    pages   = {634},
    version = {5},
    isbn    = {978-85-7383-487-1},
    url     = {https://www.embrapa.br/web/florestas/publicacoes/especies-arboreas-brasileiras},
    urldate = {2025-10-25}
}

@article{lorenzi2002arvores,
    title   = {Árvores brasileiras: manual de identificação e cultivo de plantas arbóreas nativas do Brasil (368 p.)},
    author  = {Lorenzi, Harri},
    journal = {São Paulo: Instituto Plantarum},
    year    = {2002}
}
```

---

## 📄 Licença

Este projeto é disponibilizado como software de código aberto sob os termos da licença [GNU General Public License v3.0 (GPLv3)](file://LICENSE). Consulte o arquivo `LICENSE` para mais detalhes.
