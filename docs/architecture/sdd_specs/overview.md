# Visão Geral da Arquitetura: Pipeline SDD

Este documento apresenta a arquitetura em lote (batch-oriented pipeline) responsável por orquestrar a extração de dados geoespaciais a partir de imagens de páginas isoladas. O sistema é operado estritamente via linha de comando (CLI).

## Princípios Arquiteturais
1. **Pipeline Sequencial Resiliente:** Processamento não bloqueante. Falhas em uma fase do arquivo "X" são registradas (logging) sem abortar o processamento do restante do lote do diretório corrente.
2. **Contexto por Lote (Batch Context):** Uma execução engloba um diretório contendo *N* imagens de páginas (já extraídas dos documentos) que são lidas e interpretadas sequencialmente.
3. **Parametrização Controlada:** Variáveis globais como Raio de Buffer e Projeção CRS (ex: `EPSG:4326`) são injetadas primariamente via contexto local do arquivo `.ENV`, podendo ser ativamente sobrescritas (overridden) na asserção via parâmetros da CLI/funções.

## Macro Fluxo de Processamento (CLI)
```mermaid
flowchart TD
    A[Usuário: Dispara CLI com Diretório de Imagens] --> B[Ingestão - Parse das Imagens]
    B --> C[Extração de Mapa - Segmentação Visual]
    C --> D[Georreferenciamento - Inferência Raster]
    D --> E[Extração de Pontos - Detecção e Buffer]
    E --> F[Exportação GIS - .geojson / .gpkg]
    
    %% Tratamento de erro ilustrativo
    C -- "Falha Visual" --> Erro[Grava Log de Erro explícito e Pula para próxima Imagem]
    D -- "Falha Geo" --> Erro
    Erro --> B
```

## Entidade Orquestradora (`ImageJob`)
O processamento é governado por um "loop". Cada iteração atua e transforma um `ImageJob`.
- **`ImageJob`:** Representa em memória o estado de trabalho contendo a imagem original da página, e as propriedades que vão sendo acopladas a ele (o bound-box do mapa extraído, a transformação espacial calculada, as ocorrências capturadas). Em caso de falha computacional em uma das fases operacionais, o _job_ atualiza seu `status` interno para `FAILED`, reporta detalhadamente as causas no log estruturado e finaliza graciosamente aquela iteração para o processador buscar a próxima imagem do _batch_.
