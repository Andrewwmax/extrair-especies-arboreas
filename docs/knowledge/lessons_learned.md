# Lessons Learned / Retrospectiva do Projeto

## Objetivo
Este documento armazena os problemas encontrados, as soluções aplicadas, refatorações inevitáveis e as "lições" obtidas através dos ciclos de desenvolvimento. Ele serve como Memória do Projeto para que a IA (e a equipe) não repita erros identificados na etapa de Desenvolvimento de Código (Skill 08) ou na Arquitetura.

---

## 📅 Entradas

*(Esta seção será atualizada continuamente pela Inteligência Artificial e Revisor Humano a cada ciclo iterativo SDD).*

### Exemplo de Entrada

- **Data**: AAAA-MM-DD
- **Fase**: [Código / Arquitetura / Teste]
- **Issue**: #XX - Descrição Curta
- **Problema**: Identificação de gargalo de dependência circular no serviço de X usando padrão estrutural Y.
- **Ação Tomada**: Ajustada a ordem de injeção de dependência na arquitetura (Atualizada Spec SDD-03).
- **Lição Aprendida**: "Sempre declarar interfaces de consumo estrito fora do escopo funcional se as chamamos em rotas dinâmicas do FastAPI para evitar circular imports."

---

*Adicione novas entradas abaixo utilizando o ciclo SDD*

- **Data**: 2026-04-09
- **Fase**: Código / Implementação 
- **Issue**: Isolamentos de Mapas Fotográficos
- **Problema**: Ruídos marginais na página como "ticks" de coordenadas deformavam as localizações retangulares exatas da caixa central do mapa.
- **Ação Tomada**: Em `MapExtractorService`, passamos a adotar o filtro Matemático de Ramer-Douglas-Peucker (`cv2.approxPolyDP` a 1.5% do perímetro) isolando ruídos farpados perfeitamente.
- **Lição Aprendida**: "O maior contorno não basta quando este tem penínsulas minúsculas que invadem marcações tipográficas; contornos devem ser sempre suavizados visualmente antes da extração BBox".

- **Data**: 2026-04-09
- **Fase**: Código / Implementação
- **Issue**: Georreferenciamento Sem Precisão Curva
- **Problema**: O cálculo geométrico nativo (Affine / 4 cantos) ignorava a curvatura carto/fotográfica dos mapas clássicos espaciais do IBGE (Polynomial 2). 
- **Ação Tomada**: Implementamos uma ponte em `GeoreferencingService` que ingere a malha nativa QGIS (`.points`), decifra o referencial de `gcp` via Inverso Afim e reescala ele pro crop atual; re-desentortando a matriz da curva com `gdalwarp` CLI via python subprocess.
- **Lição Aprendida**: "Rasterio e Opencv resolvem Transformações Afins fáceis, porém para calibrações de Ordem 2 e superfícies curvas espaciais exatas, o gdal cli via `subprocess` encapsulado em pastas `/tmp` supera ferramentas puras em performance, assertividade matemática nativa e facilidade".

- **Data**: 2026-04-10
- **Fase**: Código / Implementação
- **Issue**: Extração de Espécies / Sobreposição de Ocorrências e Feijões
- **Problema**: O classificador contava blobs sobrepostos de ocorrências como "um" gigantesco feijão geométrico errando o centro e a cardinalidade. Identificados e revelados, os minipicos falhavam no `cv2.moments` pois tinham área integral estritamente = 0.
- **Ação Tomada**: Adotado o protocolo Watershade/Distance Transform - Picos isolados pela Profundidade da distância (`cv2.distanceTransform` + `cv2.dilate`), e dilatados usando `MORPH_ELLIPSE(3,3)`, com fallback para `boundingRect` no Centro.
- **Lição Aprendida**: "Sempre use 'Distance Transform' para separar clusters de bolinhas uniformes aglomeradas e garanta Fallback via coordenadas x/y retas quando `m00=0` numa malha de contorno fina".

- **Data**: 2026-04-11
- **Fase**: Arquitetura / Desempenho
- **Issue**: Estouro de Memória no Processamento em Lote (OOM)
- **Problema**: O serviço de ingestão carregava todas as matrizes de imagem de um diretório na memória em uma única lista antes de iniciar o processamento, causando exaustão de ram em lotes volumosos.
- **Ação Tomada**: Refatoração do `IngestionService.process_directory` para atuar como *Generator* (`yield`). O `BatchOrchestrator` agora itera pelo stream e limpa ativamente o blob (`job.page.image_matrix = None`) logo após o processamento finalizar a exportação. Testes foram adequados com `list()`.
- **Lição Aprendida**: "Nunca carregue (Eager) grandes massas de binários/matrizes localmente sob debaixo de arrays ou listas. Use iteração tardia (Yield/Generators) para ler os datasets e force a coleta de lixo destas ramificações após terminada a exportação isolada de cada job."
