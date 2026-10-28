# Extração Geoespacial de Espécies Arbóreas

Este é um pipeline Batch de processamento de Visão Computacional de última geração feito em Python (OpenCV + GDAL + Rasterio) para extrair localizações precisas em massa de ocorrências biogeográficas de páginas escaneadas/fotografadas de mapas de livros nativos, exportando para bases GIS prontas para análise cientifica (GeoPackage e GeoJSON).

## 🧩 Arquitetura

O sistema opera um loop industrial por cada imagem em uma pasta, disparando sequêncialmente as etapas (Spec-Driven Design):

1. **Ingestão**: Carrega `.png`/`.jpg` brutos via PIL/OpenCV.
2. **Extração de Foco**: Usa `Ramer-Douglas-Peucker` (`cv2.approxPolyDP`) para isolar, limpar ruídos ("ticks") e dar Crop exclusivo no próprio retângulo do mapa central (ignorando bordas textuais dos livros).
3. **Georreferenciamento Dinâmico (Order 2 Poly)**: Carrega pontos manuais nativos do QGIS (`.points`), faz engenharia reversa do recorte para escalar o localizador nativo na página recém cortada, e utiliza `GDALWARP -order 2` via background C++ CLI para desentortar projeções esféricas/cartográficas da página de volta ao rigor topológico (EPSG:4326).
4. **Descoberta de Nós de Ocorrências**: Usa Transformações de Distância (Watershed-like via `cv2.distanceTransform`) e identificador de Picos Morfológicos Esféricos para separar "cachos" sobrepostos de manchas aglomeradas na imagem e identificar cirurgicamente as coordenadas cartesianas de cada ocorrência.
5. **GIS Exporter**: Embute geometria, metadados de raios circulares (`buffer=100km`) em instâncias Geopandas e materializa em formato `.gpkg`.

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

## 🚀 Executando o Extrator

### 🛠️ Pré-processamento e Preparação das Imagens

Antes de disparar o pipeline principal de georreferenciamento e detecção de ocorrências, os volumes dos livros devem ser preparados para que cada mapa esteja em alta resolução (PNG 1200 DPI) e nomeado de acordo com a sua respectiva espécie botânica.

A estrutura de scripts utilitários em [`src/scripts`](file:///mnt/01969D9544CEF769/GDRIVE/UFES/GIT/extrair-especies-arboreas/src/scripts) segue a seguinte sequência:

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
> Caso queira inspecionar o conteúdo textual das páginas em lote para localizar seções de mapas ou legendas antes da seleção manual, você pode utilizar o utilitário auxiliar [`extract_pdf_pages_to_text.py`](file:///mnt/01969D9544CEF769/GDRIVE/UFES/GIT/extrair-especies-arboreas/src/scripts/extract_pdf_pages_to_text.py):
> ```bash
> uv run python src/scripts/extract_pdf_pages_to_text.py "Especies-Arboreas-Brasileiras-vol-1-Livro.pdf" -i 1 -f 100
> ```

---

#### Passo 3: Converter os PDFs dos mapas para PNG a 1200 DPI

Execute o script [`src/scripts/converter_pdfs.py`](file:///mnt/01969D9544CEF769/GDRIVE/UFES/GIT/extrair-especies-arboreas/src/scripts/converter_pdfs.py) apontando para a pasta onde estão os PDFs selecionados. Ele invocará o Ghostscript gerando imagens PNG em 24-bit (`png16m`) com suavização de texto/gráficos a 1200 DPI:

```bash
uv run python src/scripts/converter_pdfs.py \
  --input_dir "vol_5/Mapas" \
  --output_dir "vol_5/pngs_1200dpi" \
  --dpi 1200
```

Os arquivos de imagem serão gerados no padrão `<nome_base_pdf>_pag_%03d.png`.

---

#### Passo 4: Renomear pares (PDF e PNG) pelo nome do espécime

Para que as saídas do SIG (GeoPackage e GeoJSON) contenham a espécie botânica correta associada às geometrias, execute [`src/scripts/rename_by_especimen_pair_pdf_png.py`](file:///mnt/01969D9544CEF769/GDRIVE/UFES/GIT/extrair-especies-arboreas/src/scripts/rename_by_especimen_pair_pdf_png.py).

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

#### Passo 5: Execução do Pipeline Central Batch

Com as imagens em alta resolução preparadas e devidamente renomeadas, execute o pipeline indicando o diretório de imagens. 

> [!IMPORTANT]
> Certifique-se de que o caminho ou nome da pasta contenha o identificador do volume (`vol_1`, `vol_2`, `vol_3`, `vol_4` ou `vol_5`) para que o sistema carregue automaticamente os Ground Control Points (GCPs) adequados em `bases/gcps/` e consolide os metadados taxonômicos:

```bash
uv run start-pipeline --dir "/caminho/para/vol_5/pngs_1200dpi" --radius 100
```

- `--dir`: **(Obrigatório)** O diretório onde residem as imagens fonte. As bases processadas terminarão numa sub-pasta `/processed`.
- `--radius`: Tamanho do buffer da área de influência ecológica da espécie (km) para posterior análise no QGIS. Padrão: 100.
- `--crs`: Projeção cartográfica de destino. Padrão: `"EPSG:4326"`.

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

Este projeto é disponibilizado como software de código aberto sob os termos da licença [GNU General Public License v3.0 (GPLv3)](file:///mnt/01969D9544CEF769/GDRIVE/UFES/GIT/extrair-especies-arboreas/LICENSE). Consulte o arquivo `LICENSE` para mais detalhes.
