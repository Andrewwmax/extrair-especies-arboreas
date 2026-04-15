---
name: Revisão de Cumprimento Mútuo
description: Valida se tudo o que o Produto queria lá atrás nas Specs foi, de fato, refletido no Código Final agora que os Testes passaram.
---

# Passo 9: Verificação Código vs Specs

## Objetivo
Garantir que a pureza do PRD e SDD Spec foi respeitada, mesmo que os testes unitários estejam passando (Testes as vezes cobrem bugs perfeitamente codificados).

## Ações
1. Re-leia os 3/4 `sdd_specs/*.md` principais e confronte os comportamentos do sistema implementados em `src/`.
2. Questione-se: "A lógica de domínio e regras vitais estão limpas e aderentes ao que a Spec prescreve?"
3. Há pontas soltas na segurança de escopo? (Ex: As rotas exigem os papéis de `role_admin` que a Spec de Usuários pedia?)
4. Ajuste o código em caso de divergência técnica (Re-rodando testes).
5. Certifique que não há débito técnico gravíssimo e declare que a Versão Candidata a Release (Release Candidate) foi estabilizada.
