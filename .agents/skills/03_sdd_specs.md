---
name: Criação das Especificações (SDD)
description: Traduz o PRD para as Especificações de Engenharia (Spec Driven Design).
---

# Passo 3: Criação das Specs SDD

## Objetivo
Analisar as necessidades declaradas no PRD e começar a definir as "caixas arquiteturais", especificando de ponta a ponta o que cada bloco fará do ponto de vista de _Engenharia_ (sem atrelar sintaxes ou linguagens, mas em nível de "contrato", "API", "módulo").

## Entradas
- Ler `docs/product/prd.md`

## Saídas
- Criar diversos arquivos em `docs/architecture/sdd_specs/` (ex: `spec_01_users.md`, `spec_02_integration.md`).
- Criar um `docs/architecture/sdd_specs/overview.md` se ajudá-lo a organizar.

## Regras
- Crie **Specs atômicas**. Cada "Feature Épica" do PRD gera uma Spec detalhada (ex: `spec_user_management.md`).
- Dentro da Spec, descreva o fluxo de dados, a modelagem (Entidades, relativas a domínios) e Assinaturas (Requests, Responses pretendidos do serviço).
- **Sem Tecnologia**: Descreve "O Componente X recebe o Evento Y e muda o estado Z da Entidade E".
- Não pule a regra da modelagem orientada ao Domínio (DDD é bem-vindo nessas specs).
