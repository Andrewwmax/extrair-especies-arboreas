---
name: Desenvolvimento Orientado a Testes (TDD Básicon)
description: Define os contratos de entrada e saída por meio de Testes Unitários de Falha antes do código ser escrito.
---

# Passo 6: Criação de Testes Base (TDD)

## Objetivo
Consolidar a abordagem SDD com o TDD rigoroso. Pegue cada Issue descrita no Passo 4 e traduza-a imediatamente em um teste (usando o framework escolhido, como `pytest`).

## Entradas
- Ler `docs/architecture/issues/`
- Ler `pyproject.toml` (ver a ferramenta de testes, e.g. pytest + pytest-asyncio).
- (Opcionalmente) ler `docs/knowledge/lessons_learned.md` para evitar armadilhas de TDD comuns no projeto (ex: vazamento de BD, threads abertas).

## Saídas
- Escrever os arquivos dentro do diretório `tests/` que atendam as issues em formato "Fail" de teste.
- O código das pastas `src/` terá APENAS interfaces vazias, `pass` ou exceções de "NotImplementedError".

## Regras
1. **Comece por Modelos e Inputs**: Primeiro as Pydantic schemas, em seguida Mapeadores (SQLAlchemy). Testar criação vs Falha.
2. Usar 'Mocks/Fixtures' adequadamente em Pytest. Ex: Use um `conftest.py` com bancos sqlite em memória ou mocks para repositórios.
3. Se envolver API (ex: FastAPI), faça `TestClient(app)` em cima do contrato de roteador esperado.
4. O teste DEVE FALHAR (Red). Execute `pytest` ao fim da escrita para comprovar.
