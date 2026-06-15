---
name: review-diff
description: Use antes de qualquer commit no RPG Master Shield, especialmente apos mudancas em models, routers, services, upload de arquivos ou regras de visibilidade. Coleta o git diff e delega ao subagent senior-reviewer (Opus) para emitir parecer critico sobre principios, regras de negocio, seguranca e testes.
---

# review-diff

Aciona o subagent senior-reviewer (Opus) para analisar o diff atual.

## Passos

1. Coletar o diff:
   git diff --stat
   git diff
   git diff --cached

2. Delegar ao subagent senior-reviewer, pedindo analise completa:
   - Principios inegociaveis (CLAUDE.md)
   - Regras de negocio
   - Seguranca (path traversal, eval, dados sensiveis)
   - Escopo da fase (docs/phases.md)
   - Resultado de pytest e npm run build

3. Apresentar o parecer do senior-reviewer ao usuario no formato padrao dele.

## Obrigatorio acionar quando o diff toca

- backend/app/models/ (schema)
- backend/app/routers/ (endpoints)
- backend/app/services/
- Qualquer upload ou manipulacao de arquivo
- Regras de visibilidade (publico/privado/descoberto/secreto)
- Isolamento entre campanhas

## Pode pular (com justificativa registrada)

- Mudanca apenas em docs/
- Fix de typo obvio em comentario/string

## Importante

O senior-reviewer nao edita nada. Se ele apontar correcoes, quem aplica e o executor â€” depois rode review-diff de novo antes de commitar.