---
name: Design e Configuração Arquitetural 
description: Define como organizar o projeto e as pastas, e requer intervenção humana para "go-no-go".
---

# Passo 5: Decisão de Arquitetura (Human in the Loop)

## Objetivo
Analisar a natureza das _Issues_ e das _Specs_ e verificar o "Pyproject.toml", a estrutura e as "Dependencies" (Stack) com o Usuário para alinhar se há ou não restrições técnicas na execução.

## Entradas
- Entender as `issues/` de alto grau de dependência.
- Ler `pyproject.toml` (Stack de bibliotecas atuais - ex: FastAPI, Pytest, Pillow, SQLAlchemy).

## Ação Ativa
1. **Analise a Stack** e infira as Pastas de Código (ex: `src/api`, `src/domain`, `src/infrastructure/database`, `tests/unit`, `tests/integration`).
2. **Escreva (se não existir)** o `docs/architecture/overview.md` documentando os padrões recomendados da linguagem Python (Injeção de dependência, Controllers, Hexagonal ou Clean Arch se for o caso).
3. **Pausar e Perguntar ao Usuário**: "Esta é a arquitetura técnica proposta e eis as dependências lidas. Os frameworks (X, Y) atendem ou devemos alterá-los agora antes do TDD?"

**Espera ativamente a intervenção de aprovação.** Se a IA encontrar erros clássicos de design de banco para as Specs, alerte o stakeholder.
