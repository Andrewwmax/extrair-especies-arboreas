# Issue 002: Serviço de Ingestão (Ingestion Service)

## Descrição
Baseado na Spec 01, este serviço atuará como carregador do diretório de imagens de entrada, gerando a coleção base de `ImageJob` para o batch processing.

## Escopo
Criar o módulo `src/services/ingestion_service.py` que:
1. Valida a existência do diretório que o CLI vai repassar.
2. Faz o list directory por arquivos `.jpg`, `.jpeg`, ou `.png`.
3. Instancia os objetos `PageImage` lendo as matrizes usando uma lib padrão (cv2.imread, pillow, ou rasterio se preferível para a arquitetura core).
4. Cria um `ImageJob` para cada imagem parseada com sucesso (estado `PENDING`).
5. Aqueles com erro de I/O em tela ganham estado `FAILED` com nota no array `errors`.

## Dependências
- Exige os domínios gerados na **Issue 001** (`ImageJob`, `PageImage`, Enum FAILED/PENDING).

## Critérios de Aceite
- Ao invocar o serviço passando uma pasta com 3 imagens reais e 1 corrompida: retornar a lista com 4 `ImageJob`, sendo 1 deles com o status `FAILED`.
- Ignorar de forma resiliente arquivos `.txt`, `.pdf` ou outras extensões ocultas (`.DS_Store`) que possam existir na pasta.

## Cenários de Falha e Mitigação
- Múltiplas imagens "gigantes" que estourem limite de RAM se carregados juntos: a resposta do serviço *deve* idealmente comportar lazy evaluation (yield) ou, sendo uma coleção, garantir que ler e dropar memória em falhas não trave as outras. O serviço primariamente atua como fábrica de Jobs em lista. Ponderaremos lazy load do binário na implementação real.
