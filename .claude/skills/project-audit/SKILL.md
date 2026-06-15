---
name: project-audit
description: Use no inicio de qualquer sessao de trabalho no RPG Master Shield, antes de implementar qualquer coisa, para auditar o estado real do projeto. Roda git status, executa pytest do backend e npm run build do frontend, confere a fase atual e o backlog, e reporta se esta pronto para trabalhar. Read-only â€” nao altera nada.
---

# project-audit

Audita o estado real do projeto antes de qualquer trabalho. Nao altera nada.

## Passos

1. Git
   git status
   git log --oneline -5
   git branch -a
   git tag

2. Backend â€” testes
   cd backend
   .venv\Scripts\activate
   pytest tests/ -v -p no:tmpdir

3. Frontend â€” build
   cd frontend
   npm run build

4. Dados locais (apenas conferir presenca, nao ler conteudo)
   Get-ChildItem backend/data/campaigns -Directory -ErrorAction SilentlyContinue | Select-Object Name

5. Fase atual e backlog
   Get-Content docs/phases.md -ErrorAction SilentlyContinue | Select-Object -First 30
   Get-Content docs/backlog.md -ErrorAction SilentlyContinue | Select-Object -First 30

## Saida esperada

## Auditoria â€” [data]
- Branch: ...
- Ultimo commit: ...
- Working tree limpa? sim/nao
- pytest: PASS X/Y | FAIL
- npm run build: PASS/FAIL
- Dados locais: presentes/ausentes
- Fase atual: X.Y
- Foco solicitado: ...
- Problemas detectados: ...
- Pronto para trabalhar: sim/nao

Se o usuario indicou um foco (ex: "mapa", "seed"), aprofunde nos arquivos daquele modulo apos o resumo geral.

## Nao faca

- Nao altere arquivos
- Nao crie branch
- Nao rode seed_demo (escreve em backend/data/)
- Nao instale dependencias