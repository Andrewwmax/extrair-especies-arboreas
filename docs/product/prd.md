# Product Requirements Document (PRD): Plataforma de Extração Automatizada de Distribuição de Espécies

## 1. Resumo Executivo
A Plataforma surge para automatizar e acelerar a coleta de dados de distribuição de espécies contidos em materiais científicos estáticos (como PDFs e imagens), solucionando um processo historicamente lento e manual. Focada em especialistas ambientais e sistemas GIS, a solução extrairá mapas, definirá o georreferenciamento e converterá pontos visuais em coordenadas padronizadas, exportando arquivos compatíveis como GeoJSON e GeoPackage.

## 2. Escopo
### O que Fazer (In-Scope)
- Ingestão de um diretório contendo imagens de páginas já extraídas (aprox. 20 páginas com mapas por lote/documento).
- Execução puramente via Interface de Linha de Comando (CLI) processando as imagens em lote sequencial (batch mode).
- Detecção e extração isolada dos mapas contidos nestas páginas.
- Georreferenciamento de mapas identificando seus contornos em comparação direta (ou indireta) com o sistema cartográfico configurado.
- Extração de pontos de visualização (ex. marcações em verde) de dentro do mapa.
- Construção automática de áreas de buffers geográficos com raio configurável (padrão via `.ENV`).
- Exportação dos dados extraídos para ambos formatos disponíveis (GeoJSON e GeoPackage - GPKG) com registro da acurácia compondo o nome do arquivo (ex: `095_saboneteira_quillaja.gpkg`).

### O que NÃO Fazer (Out-of-Scope - V1)
- Front-end complexo ou dashboard web para validações manuais: a solução V1 será exclusiva via CLI.
- Transformação do dado extraído em formatos proprietários (ex. file geodatabases proprietários como Esri GDB) fechados.
- Integração em tempo real com APIs externas de bancos de clima ou solo na etapa de extração.
- Treinamento on-the-fly pelo usuário: O pipeline usará modelos e lógicas treináveis/ajustáveis em batch, não um processo de "ensino" online no dashboard.

## 3. Requisitos Funcionais (FR)
- **FR-01 [Ingestão via CLI]:** O sistema deve aceitar a passagem de um caminho para um diretório de imagens (páginas contendo mapas, previamente extraídas) como argumento na linha de comando.
- **FR-02 [Extração de Mapa]:** O sistema deve detectar automaticamente a seção ("bounding box") de um mapa dentro de uma página que contenha textos, ignorando as demais informações textuais irrelevantes.
- **FR-03 [Georreferenciamento]:** O sistema deve aplicar o referencial espacial (lat/long ou UTM convertido para WGS84 - EPSG:4326) correlacionando o mapa extraído aos contornos conhecidos (ex: fronteiras do Brasil ou base cartográfica correspondente).
- **FR-04 [Reconhecimento de Pontos]:** O sistema deve localizar os ícones (ex: esferas e polígonos pequenos) correspondentes a ocorrência das espécies na área mapeada.
- **FR-05 [Cálculo Específico]:** O sistema deve inferir as coordenadas reais de cada ponto reconhecido com base no georreferenciamento estabelecido no mapa (FR-03).
- **FR-06 [Cálculo de Buffer]:** O sistema deve gerar polígonos de raio (buffer) ao redor dos pontos de ocorrência extraídos. O raio deverá ser configurável mediante parâmetro de função, recebendo o valor padrão definido em `.ENV` (ex: 100km).
- **FR-07 [Exportação de Dados]:** O sistema deve consolidar os pontos e buffers e gerar obrigatoriamente as exportações para os formatos GeoPackage (.gpkg) e GeoJSON (.geojson). O CRS/projeção das saídas deverá ler a variável `.ENV` (padrão EPSG:4326) e suportar override do usuário, garantindo a acurácia extraída diretamente da pipeline da visão estática no nome gerado.

## 4. Requisitos Não-Funcionais (NFR)
- **NFR-01 [Modularidade]:** O pipeline deve seguir arquitetura de estágios onde o resultado de cada etapa (ex. Ingestão -> Detecção -> Rasterização/Georref) seja serializável e continue de onde parou em caso de falha.
- **NFR-02 [Escalabilidade]:** O sistema deve suportar processamento particionado, lidando com centenas de imagens concorrentemente ao escalar instâncias ou processos paralelos (batch mode).
- **NFR-03 [Desempenho]:** O tempo médio de extração pontual por página (documento sem percalços acentuados) deve ser o fator alvo de 1 a 3 minutos para substituir a operação de "horas" reportada atualmente.
- **NFR-04 [Extensibilidade]:** A arquitetura deve permitir anexar novos provedores de visão computacional (ex. atualização ou troca de rede neural de detecção de pontos) sem quebrar o pipeline.
- **NFR-05 [Padrão Geográfico]:** Todos os vetores gerados deverão obrigatoriamente padronizar a saída conforme o CRS default do `.ENV` (ou do parâmetro que o tenha substituído).
- **NFR-06 [Tolerância a Erros na Extração]:** O processo batch em lotes não pode ser interrompido nem bloqueado em função de uma imagem de mapa corrompida, extração incorreta ou erro de georeferenciamento individual. A falha apenas gera log explícito na operação daquele arquivo, dando continuidade natural ao diretório.

## 5. Critérios de Sucesso / Métricas
- **Produtividade:** Redução do tempo de extração para menos de 5% do tempo manual estimado para a mesma amostragem de dados.
- **Acuidade Posicional:** Erro médio do georreferenciamento da etapa automatizada de pontos estar dentro de um limiar tolerável (a definir/calibrar com o stakeholder).
- **Taxa de Confiança do Mapa:** Obter mais do que X% de mapas perfeitamente isolados na imagem de ponta a ponta, sem extração de falsos positivos textuais.

## 6. Timeline Estimada
*(A depender do escopo e alocação de equipe técnica a ser aprovada após a definição de Arquitetura. Mas espera-se um MVA em curtos sprints de poucas semanas devido ao uso de módulos paralelos).*
