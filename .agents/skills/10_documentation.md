---
name: Geração de Documentação
description: Finaliza a interface do projeto de forma técnica, atualizando os readmes e documentos expostos ao mundo externo.
---

# Passo 10: Documentação Baseada em Código

## Objetivo
Deixar claro para novos desenvolvedores, e para usuários/API clients, como o sistema desenvolvido pode ser inicializado, construído e integrado, baseado nas Specs e no Código fonte atual.

## Ações
1. Crie/Atualize o arquivo global `README.md` relatando o propósito, como rodar, endpoints cruciais.
2. Formular documentação OpenAPI extra (`openapi.json` se via FastAPI).
3. Gerar um `docs/architecture/diagrams/` se for interessante representar fluxos novos (em mermaid.js ou plantUML).

## Postura
Esta etapa é o acabamento cosmético mas incrivelmente vital da comunicação. Descreva as credenciais de banco necessárias, variáveis em um arquivo de template `.env.example`, etc.
