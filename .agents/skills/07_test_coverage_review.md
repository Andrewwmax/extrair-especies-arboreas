---
name: Revisão de Cobertura de Testes
description: Verifica se os testes traduziram perfeitamente todas as demandas das Issues (Specs).
---

# Passo 7: Validação Testes vs Specs

## Objetivo
Atuar como revisor (QA e Arquiteto) antes do Desenvolvedor botar a mão na massa. Avaliar se cada arquivo em `tests/` criados aborda as nuances das `issues/` de forma exaustiva.

## Entradas
- Ler a totalidade das Issues `docs/architecture/issues/`.
- Ler os arquivos escritos em `tests/`.

## Ações
1. Cruze mentalmente "Há uma rota X descrita na Issue? Há um teste de Success(200) e Error(400) para ela?".
2. Verifique dados limite, conversões de imagem, requisições de API REST e queries de banco (se as issues citarem SQLAlchemy ou FastAPI).
3. **Pausar**: Notifique eventuais ausências críticas na estrutura do Teste e corrija os testes se necessário. Emita o "Selo de Cobertura SDD".
