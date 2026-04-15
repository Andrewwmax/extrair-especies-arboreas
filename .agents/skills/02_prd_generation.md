---
name: Geração do PRD
description: Transforma o Alto Nível do Produto em Documento de Requisitos (PRD).
---

# Passo 2: Geração do PRD

## Objetivo
Elaborar as restrições, requisitos funcionais e não funcionais baseados na `high_level_description.md`.

## Entradas
- Ler `docs/product/high_level_description.md`

## Saídas
- Sobrescrever `docs/product/prd.md` com o artefato de produto de fato.

## Regras
O arquivo gerado deve conter minimamente:
1. **Resumo Executivo**
2. **Escopo (O que Fazer / O que NÃO Fazer)**
3. **Requisitos Funcionais (FR)** com IDs (ex: FR-01, FR-02).
4. **Requisitos Não-Funcionais (NFR)** com IDs (NFR-01, etc).
5. **Critérios de Sucesso / Métricas**.
6. **Timeline Estimada (Se houver)**.

**Restrição**: Foque _apenas_ em Produto. Não cite classes, bibliotecas (como FastAPI, SQLAlchemy) neste artefato. Ele deve ser puramente funcional.
