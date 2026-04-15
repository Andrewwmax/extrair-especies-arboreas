---
name: Retrospectiva e Lições Aprendidas (Knowledge Store)
description: Grava os aprendizados na base e finaliza o Waterfall do SDD processando ativamente as melhorias.
---

# Passo 11: Retrospectiva SDD (Lessons Learned)

## Objetivo
Analisar as anotações acumuladas de mitigação da Etapa 8 (Código) e Etapa 5 (Arquitetura) e **escrevê-las permanentemente** no arquivo da Base de Conhecimento, criando precedentes valiosos para os próximos ciclos de IA neste projeto.

## Entrada Obrigatória
- Memória temporal da IA de todas as "batalhas de código" ocorridas nas tasks anteriores (erros obscuros, tipagem chata, workarounds usados).

## Saídas
- Adicionar blocos de texto rigorosos e informativos no arquivo de Conhecimento do time: `docs/knowledge/lessons_learned.md`.

## Regras Ativas
- **Aja Editando**. Invoque a reescrita do arquivo `docs/knowledge/lessons_learned.md` seguindo o template base que está lá dentro.
- Foque em **causa e solução** e cite a fase onde a anotação seria útil de ser evitada futuramente (Ex: "A causa foi X no FastAPI, a solução foi fazer Y na injeção. Deveríamos corrigir isso já na fase de SDD Spec de Módulos (Skill 03)").
- **Sucesso Absoluto**: Fim do ciclo de template! Comemore o fluxo que passou das Specs e fechou uma release polida.
