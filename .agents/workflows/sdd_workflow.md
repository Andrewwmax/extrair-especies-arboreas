---
description: Pipeline de Desenvolvimento SDD Assistido por IA (Completo)
---

# Fluxo de Trabalho SDD Assistido por IA (Waterfall)

Este workflow define as etapas exatas do ciclo de vida do desenvolvimento de um novo projeto (ou feature) seguindo o padrão Spec Driven Design (SDD).

## Etapas do Workflow

// turbo
1. **Analise e Descreva o Produto.** Use a skill de Definição de Produto em `.agents/skills/01_product_description.md` para refinar a descrição do problema.
2. **Gere o PRD.** Crie o Documento de Requisitos do Produto referenciando a skill `.agents/skills/02_prd_generation.md`.
3. **Crie as Especificações (SDD).** Transforme o PRD em especificações agnósticas a tecnologia usando a skill `.agents/skills/03_sdd_specs.md`.
4. **Quebre as Especificações em Issues Atômicas.** Utilize a skill `.agents/skills/04_issue_generation.md`.
// turbo
5. **Debate e Desenho Arquitetural.** Leia a `.agents/skills/05_architecture_design.md` para a análise e aprovação de sistema.
6. **Desenvolvimento Orientado a Testes (TDD).** Com as issues de specs em mãos, crie os testes usando a skill `.agents/skills/06_tdd_development.md`.
7. **Revisão de Cobertura das Specs.** Invoque a skill `.agents/skills/07_test_coverage_review.md` para validar a cobertura.
8. **Loop de Código e Anotação de Aprendizado.** Proceda para a implementação baseando-se nos testes falhos. Utilize as instruções da `.agents/skills/08_code_development.md`, documentando erros persistentes para mitigação em tempo real.
9. **Validação Final do Código.** Execute a skill `.agents/skills/09_spec_code_review.md` para inspecionar os contornos das Issues.
10. **Geração da Documentação.** Finalize o escopo do código documentando de acordo com `.agents/skills/10_documentation.md`.
// turbo
11. **Retrospectiva.** Preencha ativamente os dados na base de conhecimento usando a skill `.agents/skills/11_lessons_learned.md`.
