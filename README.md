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

A raiz do projeto provê um executor CLI pronto a partir do módulo `main.py`. Se estiver com `uv` ativo:
```bash
uv run start-pipeline --dir "/caminho/para/pasta_dos_livros/imagens" --radius 100
```
- `--dir`: **(Obrigatório)** O diretório onde residem as imagens fonte. As bases processadas terminarão numa sub-pasta `/processed`.
- `--radius`: Tamanho padrão para inflar o diâmetro da influência ecológica da espécie num polígono fechado para o QGIS analisar conflitos posteriormente. Padrão: 10.
- `--crs`: Qual é a rede mundial cartográfica mandatória. Padrão: "EPSG:4326".

### Modo Inspeção (Visual Debug Pipeline)
Durante o processamento computacional da Detecção, para entender distorções em mapas complexos, o script gera automaticamente artefatos passo-a-passo (Calor de Feijões de Ocorrência, Máscaras de Picos matemáticos, Overlay de cruzamento vermelho) na pasta gerada dinamicamente:
`bases/debug_occurrences/`.

## 🧪 Testes
Com 100% de cobertura baseada em TDD (Test-Driven Development), para rodar localmente a prova arquitetural:
```bash
uv run pytest
```
