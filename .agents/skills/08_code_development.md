---
name: Loop de Desenvolvimento de Código
description: Fase interativa (Green) de escrita de código na pasta `src/` mirando na aprovação da suite de testes.
---

# Passo 8: Desenvolvimento de Código (Code Loop)

## Objetivo
Dar vida ao software. Substituir os `pass` e `NotImplementedError` da pasta `src/` pela lógica robusta (Business Logic) demandada pelas Issues, e aprovar _todos_ os testes (`pytest`).

## Entradas
1. Ler os testes configurados.
2. Ler fortemente o arquivo de mitigação de erros: `docs/knowledge/lessons_learned.md`. **Não repita erros previamente anotados aqui!** Ex: se o arquivo diz que transações de BD dão problema num contextmanager, aplique a mitigação.

## Regras
1. **Atacando por Blocos**: Resolva uma sub-pasta/Issue de cada vez.
2. Escreva código eficiente, limpo, PEP-8 (utilize isort/black se disponível), com tipagem (`mypy`).
3. **Execute os Testes**: Após codar um módulo, rode a suíte ou pytest especifico.
4. **Ciclo de Correções**: Falhas no teste requerem a análise do Traceback e Correção.

## 🚨 Mitigação Dinâmica (Aprendizagem Ativa)
Se durante a tentativa de fazer um teste passar você perder mais de 2 "loops" ou enfrentar "comportamentos esquisitos" imprevistos (ex: FastAPI rejeitando CORS por um typo, ou Pydantic bugando com Optional):
- ANOTE ISSO TEMPORARIAMENTE na cabeça. 
- Quando finalmente o código funcionar e a refatoração passar, use essas anotações temporárias no **Passo 11** para preencher o _Lessons Learned_ e retroalimentar.
