# Issue 007: Orquestrador Batch e Isolamento de Loop

## Descrição
Com todos os micro-serviços do pipeline isolados e recebendo a mesma entidade stateful `ImageJob`, precisamos amarrar tudo controlando o Batch completo e garantindo que exceções computacionais pesadas (Geoboundaries ou Masking Image) não quebrem as imagens posteriores.

## Escopo
Criar `src/domain/orchestrator.py`:
1. Método init que recebe o objeto de configuração montado.
2. Método `run(directory: str) -> None`:
3. Injeta o directory no `ingestion_service` recebendo o List[ImageJob] gerado dinamicamente com status default.
4. Gera laço "For": `for job in batch_jobs:`.
5. Em cada passo dentro do "For", implementa uma estrutura resiliente profunda (usando decorators de fallback ou try/except exaustivo por classe de CV/Math).
6. Invoca os serviços repassando as instâncias na exata cascata mapeada no overview: MAP -> GEOREF -> OCCURRENCE -> EXPORT.
7. Dispara logger no terminal contendo barra de tempo estimando o Job atual. O `log.info` só emite Warning/Erros para prints que mudam o status daquele `Job`.

## Dependências
- Absorver as classes providas da **Issue 002 até a Issue 006** para importar os singletons do processamento.

## Critérios de Aceite
- Executar um pipeline rodando dezenas de mock `Jobs` no qual o orquestrador obrigatoriamente força um throw_exception fake no loop 2: o loop de número 3 a dezenas seguintes deve terminar perfeitamente até o Export de Arquivo e o console acusar FAILED apenas de forma visual para o Loop 2, terminando o script global em exit status 0.

## Cenários de Falha e Mitigação
- Exceção não controlável da biblioteca openCV por falha de ponteiro de C: Em python, a tratativa englobando o Job garantirá a sobrevivência da CLI sem _segfault_. A issue requer focar na separação da variável do catch iterando a cada etapa, nunca fazendo break no `for`.
