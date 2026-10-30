# Guia de Integração: Sanitização e Schemas de Validação de Nomenclaturas

Este documento serve como especificação técnica e guia de replicação para que outros sistemas (microsserviços, backends, pipelines ETL, filas de processamento ou dashboards) implementem com 100% de paridade a estrutura de **sanitização de nomenclaturas botânicas** e os **contratos de validação de entrada/saída** desenvolvidos nesta plataforma.

---

## 1. Visão Geral da Arquitetura

O objetivo desta estrutura é eliminar inconsistências em nomes de arquivos, tabelas de atributos GIS e trocas de mensagens entre sistemas ao lidar com literatura botânica e dados geoespaciais:

1. **Sanitização Estrita**: Qualquer nomenclatura botânica é normalizada para conter **exclusivamente letras minúsculas (`[a-z]`) e underscore (`_`)** como separador de palavras.
   * Apóstrofos (ASCII `'` e tipográficos `’`, `‘`, `` ` ``) e caracteres especiais (`-`, `–`, `—`, `/`, `\`, `&`, `+`, pontuações, parênteses) são convertidos ativamente em `_`.
   * Acentuação é convertida para seu correspondente alfabético exato sem acento (`ã`, `á`, `ê`, `ó` $\rightarrow$ `a`, `e`, `o`), e cedilha `ç`/`Ç` vira `c`.
   * Números (`0-9`) e resíduos não-alfabéticos são descartados.
   * Underscores repetidos são colapsados (`_+` $\rightarrow$ `_`) e bordas são limpas (`strip('_')`).
2. **Contratos de Validação (Entrada e Saída)**:
   * **Python**: Modelos **Pydantic V2** com validação em tempo de execução e tipagem estrita.
   * **Linguagens Neutras (Node/TypeScript, Go, Java, Web)**: Arquivos **JSON Schema (Draft 2020-12)** independentes de linguagem.

---

## 2. Pacote de Arquivos para Anexar/Copiar ao Outro Sistema

Ao migrar ou integrar essa estrutura em outro repositório ou serviço, copie a árvore abaixo:

```text
seu_sistema/
├── schemas/
│   ├── __init__.py                     # Exportação centralizada dos tipos e funções
│   ├── sanitizer.py                    # Função de sanitização e tipo Pydantic SanitizedNomenclature
│   ├── input.py                        # Modelos de validação de entrada (Batch e Single Item)
│   ├── output.py                       # Modelos de validação de saída (Job, GIS, Volume)
│   ├── export_json_schemas.py          # Script gerador de especificações JSON Schema
│   └── json_schemas/                   # ESPECIFICAÇÕES NEUTRAS (JSON Schema Draft 2020-12)
│       ├── batch_input_schema.json
│       ├── single_image_input_schema.json
│       ├── page_image_input_schema.json
│       ├── job_output_schema.json
│       ├── occurrence_record_schema.json
│       ├── consolidated_volume_schema.json
│       └── batch_execution_summary_schema.json
└── tests/
    ├── test_sanitizer.py               # Suíte de testes unitários da sanitização
    └── test_schemas.py                 # Suíte de testes dos contratos de entrada/saída
```

### Links Diretos dos Arquivos Fonte neste Repositório:
* [`src/schemas/sanitizer.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/sanitizer.py)
* [`src/schemas/input.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/input.py)
* [`src/schemas/output.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/output.py)
* [`src/schemas/export_json_schemas.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/export_json_schemas.py)
* [`src/schemas/__init__.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/__init__.py)
* [`src/schemas/json_schemas/`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/src/schemas/json_schemas)
* [`tests/test_sanitizer.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/tests/test_sanitizer.py)
* [`tests/test_schemas.py`](file:///mnt/01969D9544CEF769/GDRIVE/Momentum/04_Codigo_e_Processamento/01_Scripts/extrair-especies-arboreas/tests/test_schemas.py)

---

## 3. Especificação do Algoritmo de Sanitização

Se o outro sistema for implementado em Python ou reescrito em outra linguagem (ex: JavaScript/TypeScript, Go, Rust), o algoritmo **deve** seguir as seguintes etapas:

### Pseudocódigo Oficial:
1. **Decomposição Unicode NFKD**:
   * Decompor caracteres acentuados em caractere base + marca diacrítica combinante (Combining Diacritical Mark).
   * Descartar as marcas combinantes (`unicodedata.combining(c) == 0`).
   * *Resultado*: `ç` $\rightarrow$ `c`, `ã` $\rightarrow$ `a`, `ê` $\rightarrow$ `e`. Caracteres como `’` não são combinantes e permanecem intactos nesta fase.
2. **Substituição de Separadores por Underscore (`_`)**:
   * Mapear todos os caracteres da classe regex:
     ```regex
     [\s\-_–—.,:;/\\|()\[\]{}<>\x27"\u2018\u2019\u201c\u201d`´+*&#@%~^]+
     ```
   * Substituí-los por `_`.
3. **Conversão para Minúsculas**:
   * Converter toda a string para minúsculas (`.lower()`).
4. **Filtro Estrito Alfabético**:
   * Remover qualquer caractere que não pertença a `[a-z_]`. (Isso elimina dígitos `0-9` e resíduos não-latinos).
5. **Colapso e Limpeza de Bordas**:
   * Substituir `_+` por um único `_`.
   * Aplicar `.strip('_')`.

### Matriz de Validação / Casos de Teste Obrigatórios:

| Entrada de Teste | Saída Esperada | Justificativa |
| :--- | :--- | :--- |
| `Pau-D’alho Gallesia integrifolia` | `pau_d_alho_gallesia_integrifolia` | Apóstrofo tipográfico `’` e hífen viram `_` |
| `pau_d’alho_gallesia_integrifolia.png` (stem) | `pau_d_alho_gallesia_integrifolia` | Correspondência idêntica com o texto |
| `Pau-d'alho (Gallesia integrifolia)` | `pau_d_alho_gallesia_integrifolia` | Apóstrofo ASCII `'` e parênteses viram `_` |
| `pau-d’arco-amarelo – Tabebuia serratifolia` | `pau_d_arco_amarelo_tabebuia_serratifolia` | Travessão en-dash `–` vira `_` |
| `carvalho-do-cerrado (Roupala Montana)` | `carvalho_do_cerrado_roupala_montana` | Hífens e parênteses viram `_` |
| `cerejeira-da-amazônia (Amburana acreana)` | `cerejeira_da_amazonia_amburana_acreana` | `ô` $\rightarrow$ `o`, hífens e parênteses viram `_` |
| `gonçalo-alves (Astronium fraxinifolium)` | `goncalo_alves_astronium_fraxinifolium` | `ç` $\rightarrow$ `c`, hífen e parênteses viram `_` |
| `095_saboneteira_quillaja` | `saboneteira_quillaja` | Número `095` descartado |
| `Cedro-Rosa & Canafístula` | `cedro_rosa_canafistula` | `&` e hífen viram `_`, `í` $\rightarrow$ `i` |
| `Louro-Pardo / Cordia trichotoma` | `louro_pardo_cordia_trichotoma` | Barra `/` vira `_` |

---

## 4. Como Usar nos Diferentes Ambientes

### Cenário A: O outro sistema é em Python (FastAPI, Flask, Celery, Worker)

#### 1. Instalar dependências mínimas:
```bash
pip install "pydantic>=2.0"
```

#### 2. Importar e usar o Sanitizador diretamente:
```python
from schemas.sanitizer import sanitize_nomenclature

nome_limpo = sanitize_nomenclature("Pau-D’alho Gallesia integrifolia")
# Retorno: "pau_d_alho_gallesia_integrifolia"
```

#### 3. Validar entradas de API / Chamadas de Função:
```python
from schemas.input import BatchExecutionInput, SingleImageJobInput

# Validação automática da requisição
payload = {
    "directory_path": "/var/data/vol_1",
    "buffer_radius_km": 0.5,
    "crs_projection": "EPSG:4326",
    "species_nomenclature_override": "Pau-D’alho" # Automaticamente sanitizado para 'pau_d_alho'
}

validated_input = BatchExecutionInput(**payload)
print(validated_input.species_nomenclature_override) 
# Imprime: pau_d_alho
```

#### 4. Serializar saídas para entrega a outros serviços:
```python
from schemas.output import JobExecutionOutput, ExportedArtifactsOutput

output = JobExecutionOutput(
    job_id="a1b2c3d4-e5f6-7890-abcd-1234567890ef",
    status="EXPORTED",
    species_nomenclature="carvalho-do-cerrado (Roupala Montana)", # Sanitizado para carvalho_do_cerrado_roupala_montana
    confidence_accuracy=0.95,
    crs_projection="EPSG:4326",
    exported_files=ExportedArtifactsOutput(
        gpkg_path="/data/carvalho_do_cerrado_roupala_montana_acc_0_95.gpkg",
        geojson_path="/data/carvalho_do_cerrado_roupala_montana_acc_0_95.geojson"
    ),
    occurrences_count=12
)

# Exporta JSON perfeitamente compatível
json_response = output.model_dump_json(indent=2)
```

---

### Cenário B: O outro sistema é em Node.js / TypeScript

Copie a pasta `json_schemas/` e utilize uma biblioteca de validação padrão, como o **Ajv**:

#### 1. Instalar Ajv:
```bash
npm install ajv
```

#### 2. Implementação do Sanitizador equivalente em TypeScript / JavaScript:
```typescript
export function sanitizeNomenclature(value: string): string {
  // 1. Decomposição Unicode NFKD para separar acentos
  const nfkd = value.normalize("NFKD");
  
  // 2. Remove marcas diacríticas combinantes (\u0300 a \u036f)
  const withoutAccents = nfkd.replace(/[\u0300-\u036f]/g, "");

  // 3. Substitui apóstrofos, hífens, pontuações e separadores por underscore
  const separatorsPattern = /[\s\-_–—.,:;/\\|()[\]{}<>'\"‘’“”`´+*&#@%~^]+/g;
  const substituted = withoutAccents.replace(separatorsPattern, "_");

  // 4. Minúsculas e manter apenas letras minúsculas e underscore (descarta números e símbolos)
  const lettersOnly = substituted.toLowerCase().replace(/[^a-z_]/g, "");

  // 5. Colapsar múltiplos underscores e fazer trim
  return lettersOnly.replace(/_+/g, "_").replace(/^_+|_+$/g, "");
}
```

#### 3. Validar o Payload JSON usando os JSON Schemas:
```typescript
import Ajv from "ajv";
import batchInputSchema from "./json_schemas/batch_input_schema.json";

const ajv = new Ajv({ allErrors: true });
const validate = ajv.compile(batchInputSchema);

const data = {
  directory_path: "/dados/imagens",
  buffer_radius_km: 1.0,
  crs_projection: "EPSG:4326"
};

const valid = validate(data);
if (!valid) {
  console.error("Erros de validação:", validate.errors);
}
```

---

## 5. Manutenção e Regeneração dos JSON Schemas

Sempre que um modelo Pydantic for alterado em `src/schemas/input.py` ou `src/schemas/output.py`, execute o comando abaixo para sincronizar os arquivos JSON Schema:

```bash
uv run python -m src.schemas.export_json_schemas
```

Os 7 arquivos em `src/schemas/json_schemas/` serão regerados automaticamente e estarão prontos para serem distribuídos aos outros sistemas consumidores.
