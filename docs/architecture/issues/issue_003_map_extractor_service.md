# Issue 003: Serviço de Segmentação de Mapa (Map Extractor)

## Descrição
Baseado na Spec 02, o objetivo aqui é desenvolver algoritmos de visão computacional em um módulo estruturado para distinguir o "mapa fotográfico" do texto científico ao redor da folha escaneada.

## Escopo
Criar o módulo `src/services/map_extractor_service.py` injetando instâncias de `ImageJob`.
Deve conter um método `process(job: ImageJob)`:
1. Pular execução imediatamente se `job.status == FAILED`.
2. Pegar `job.page.image_matrix`.
3. Aplicar limiarizações ou detecção de contornos via openCV (`cv2.findContours` etc) procurando pela feature geométrica com pontuação compatível (tamanho de área substancial compatível a um mapa).
4. Gerar as coordenadas do polígono de corte e construir o artefato da classe `MapRegion`.
5. Acoplar em `job.map_region` e mudar o status para `MAP_EXTRACTED`.

## Dependências
- **Issue 001** (Domínios de `MapRegion` e enum update).

## Critérios de Aceite
- Ao se alimentar função com um mock de página possuindo mapa retangular centralizado entre parágrafos, o serviço retorna sucesso extraindo unicamente a tupla do mapa.
- Se o ruído impedir descoberta ou acusar baixa viabilidade geométrica, a função mutaciona logando `.errors.append('Mapa não detectado de forma contundente')` e assinala STATUS=`FAILED`. Não dá crash do software.

## Cenários de Falha e Mitigação
- "Múltiplos pequenos mapas". V1 deve se concentrar em pegar o maior boundingRect provável. 
- "Falsa detecção como título". Definir threshold mínimo de área em percentual contra a tela total.
