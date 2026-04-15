# High Level Description: Plataforma de Extração Automatizada de Distribuição de Espécies

## Visão Sistêmica Geral
A plataforma tem como objetivo transformar a extração manual de dados de mapas de distribuição de espécies em um processo totalmente automatizado. O sistema fará a ingestão de PDFs e imagens (artigos e livros), extraindo mapas, reconhecendo seus contornos geográficos e pontos de ocorrência. Em seguida, os converterá em dados geoespaciais georreferenciados (ex: latitude/longitude) e exportará para formatos padrão de mercado (GeoJSON, GeoPackage). O sistema operará em um pipeline modular que prioriza automação através de visão computacional, previsibilidade, e reusabilidade dos dados em ambientes de GIS.

## Público-Alvo
- **Especialistas em Geotecnologia e Analistas Ambientais:** Que precisam compilar dados para estudos, planejamento e licenciamento.
- **Pesquisadores e Cientistas (Biólogos, Ecólogos):** Que necessitam cruzar dados históricos de ocorrência de espécies com mapas atuais sem passar por longas jornadas de extração manual.
- **Entidades de Monitoramento e Conservação:** ONGs e instituições públicas que dependem de dados estruturados para tomadas de decisão sobre preservação de biomas e planejamento territorial.

## Perguntas Fundamentais
1. Como podemos garantir alta precisão na extração de coordenadas a partir de imagens que não possuem marcações geográficas explícitas?
2. Como a solução validará as inconsistências visuais dos mapas baseados em OCR ou extração computacional de imagem?
3. O quanto do processamento será automatizado versus ajustado por validação manual guiada (human-in-the-loop)?
4. Qual é o tempo aceitável para processar grandes volumes de documentos (ingestão em lote)?

## Pilares do Produto
1. **Automação de Ponta a Ponta:** Eliminação do esforço manual desde o upload do arquivo PDF até o download do formato GIS (GeoPackage/GeoJSON).
2. **Precisão por Visão Computacional:** Georreferenciamento autônomo baseado no contorno geográfico existente na imagem contraposto às bases cartográficas oficiais.
3. **Escalabilidade Modular:** Arquitetura particionada que permite rodar de forma isolada extração, geolocalização e geração de áreas de influência (buffers).
4. **Integração Descomplicada:** Foco na interoperabilidade direta com o ecossistema GIS (QGIS, ArcGIS) sem necessidade de transformação de dados prévia por parte do usuário.

## Questões para o Stakeholder
1. **Bases de Treinamento e IA:** Existem bases de mapas de treinamento para as etapas de reconhecimento em visão computacional além das imagens contidas nos subdiretórios em `especies_arboreas/`? 
- Sim, separei agora em `bases/`, com `test/` e `validation/`
2. **Tolerância a Erros:** Qual é o nível aceitável de incerteza (erro de margem posicional, taxa de falha no recorte de mapas) para o georreferenciamento de pontos extraídos de materiais antigos?
- Aqui, não deve ser bloqueado a execução em caso de falha, apenas registrar o erro e continuar com o processamento, porém deve ser explicíto, (vamos tentar anotar a precisão no nome do arquivo, ex: 095_saboneteira_quillaja.gpkg).
3. **Validação Humana (Human-in-the-loop):** A proposta inclui menção a validação assistida. O pipeline precisará de um front-end (dashboard web) já nessa V1?
- Não, será apenas via linha de comando, front-end é para o futuro distante.
4. **Volume de Escala Lote:** Aproximadamente quantos documentos (e mapas por documento) devem ser processados por lote e qual a resposta esperada em latência ou throughput?
- Creca de 20 mapas por documento, a quantidade de documentos nesse momento deve ser apenas 1, lembrando que a entrada deve ser uma pasta com as páginas já extraídas (acho que colocar essa etapa de extração e identificação das páginas com os mapas muito onerosa, então considere que a entrada já será as imagens das páginas extraídas).
5. **Especificações Geográficas:** As exportações utilizarão sempre EPSG:4326? Seria interessante padronizar ou expor também os dados de crs/projeções para os buffers geográficos criados?
- As entradas devem ser genéricas, assim como as saídas, o usuário deve poder escolher o formato de saída, mas sempre deve ser possível exportar para GeoJSON e GeoPackage.
- O buffer deve ser gerado automaticamente com um raio de 100km, mas o usuário deve poder escolher o raio de buffer.
- CRS e projeções devem ser definidas em variáveis globais, utilizando o EPSG:4326 como padrão, definindo-a no .ENV, mas deve ser possível alterar.