# Issue 008: Interface CLI e Controle de Argumentos

## Descrição
Prover o encapsulamento moderno do script Python para ser invocado pelo stakeholder via terminal, aderindo aos parâmetros requeridos por ambiente (`.ENV`) com sobresscrição nativa flexível.

## Escopo
Criar arquivo principal `src/main.py`:
1. Fazer setup de logging formater (Rich ou colorlog minimalista no core).
2. Construir parser atrelado a `click` ou `argparse`.
   - `--dir <path>`: Required argument. Posição da montagem do batch.
   - `--radius <float>`: Optional. Se em branco, deve ler de `os.environ.get('DEFAULT_BUFFER_RADIUS_KM', 100)`.
   - `--crs <string>`: Optional. Ligar ou falhar back para `DEFAULT_EXPORT_PROJECTION="EPSG:4326"`.
3. Validar consistência do input local (O diretório apontado existe?).
4. Fazer Boot do logger inicial ("Starting Flora Extraction Batch Pipeline... V1").
5. Assinar passagem de argumentos para instanciar o objeto de Configuração no `Orchestrator` final (Issue 7) e iniciar o run().

## Dependências
- `python-dotenv` instalado para simular injecões default.
- Lib de parser de terminal do framework da escolha (`click`, `typer` ou `argparse`).
- **Issue 007** construída.

## Critérios de Aceite
- Ao invocar `$ python -m src.main --help`, a janela emite o manifesto ensinando a usar com os parâmetros acima mencionados.
- Errar um path aborta informando amigavelmente ("Diretório base Inexistente") com o exit code = 1 real (Falha de usuário).
- Passar Path correto incita a barra do orquestrador com logging verboso apenas dos falhos.

## Cenários de Falha e Mitigação
- "Míssmatch de variáveis Default": Fazer o `python-dotenv` load explicitly com fallback hardcoded no parser da CLI para evitar o crash de `.env inexistente` no clone inicial.
