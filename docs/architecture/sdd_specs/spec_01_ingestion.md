# Spec 01: Ingestão de Páginas (Batch Directory)

## Propósito
Este módulo garante a leitura primária das folhas contendo os mapas, que são recebidas como argumento do serviço e oriundas do lote, visando montar o estado do processamento. 

## Fluxo de Dados e Comportamento
1. **Request:** Inicialização recebendo o caminho do diretório de imagens. O serviço também acessa e compõe as variáveis de escopo (`CRS default`, `Buffer Raio`).
2. **Ação:** O serviço varre os subdiretórios ou nível root do target informado. Para cada `.png` / `.jpeg`, instancia-se a entidade `ImageJob`. Imagens com quebra no parse do binário são detectadas com `Erro` e isoladas.
3. **Response:** Uma coleção sequencial de instâncias prontas para ingressar na orquestração de processamento geográfico.

## Modelagem de Domínio e Entidades

### `Entity: PageImage`
- `filepath`: String
- `filename`: String (Ex: "page_20_tabebuia.png" - útil para retenção de metadata na hora da criação do arquivo exportado)
- `binary_content` / `image_matrix`: Dado computacional em memória (ex: handle bruto da imagem)

### `Entity: ImageJob`
- `id`: ID Único Universal
- `page_image`: `PageImage`
- `status`: Enum (`PENDING`, `MAP_EXTRACTED`, `GEOREFERENCED`, `FAILED`, `COMPLETED`)
- `errors`: List<String> (Ex: "Formato incorreto ou imagem muito danificada.")

### `API / Contrato do Serviço`
- **Method `InitializeBatch`**
  - **In:** `directory_path` (string), `global_config` (Objeto contendo fallback de overrides)
  - **Out:** `List<ImageJob>`
