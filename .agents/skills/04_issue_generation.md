---
name: Geração de Issues Atômicas
description: Transforma as SDD Specs (Passo 3) em unidades de execução (Issues).
---

# Passo 4: Quebrando Specs em Issues

## Objetivo
Analisar as rotinas contidas em cada documento dentro de `docs/architecture/sdd_specs/` e derivar um subconjunto de _Issues_ técnicas e granulares de engenharia.

## Entradas
- Ler todos os arquivos em `docs/architecture/sdd_specs/`

## Saídas
- Criar arquivos em `docs/architecture/issues/` (ex: `issue_001_db_models_user.md`, `issue_002_user_auth_service.md`).

## Regras
1. Em Python e sob SDD, uma issue atômica geralmente deve descrever um bloco lógico isolado (um modelo SQLAlchemy, um schema Pydantic, um router FastAPI).
2. O artefato gerado para cada Issue deve conter:
   - Título (Issue)
   - Do que se trata (Baseado na Spec)
   - Cenários de falha conhecidos a se mitigar.
   - Critérios de Aceite (Pronto é quando X acontece).
3. Faça numeração auto-incremental para manter ordem (ex: `001_`, `002_`).
4. **Dependências**. Indique dentro da Issue se ela depende de outra (ex: "Para criar este router, precisa-se do repositório gerado na Issue 001").
