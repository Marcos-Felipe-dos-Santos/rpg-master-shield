---
name: safe-commit
description: Use para preparar e criar um commit no RPG Master Shield com seguranca. Valida que testes passam, que a mensagem segue Conventional Commits, que backend/data/ e arquivos sensiveis nao estao no stage, e entao commita. NUNCA faz git push â€” push e sempre manual e sob aprovacao do usuario.
---

# safe-commit

Valida e prepara o commit. NUNCA faz push.

## Passos

1. Testes (abortar se falhar)
   cd backend; .venv\Scripts\activate; pytest tests/ -v -p no:tmpdir
   cd ../frontend; npm run build

2. Mensagem â€” validar Conventional Commits
   - Prefixos: feat:, fix:, refactor:, chore:, docs:, test:
   - Ingles, imperativo ("add", nao "added")
   - Titulo <= ~72 caracteres

3. Verificar stage contra dados sensiveis â€” abortar se aparecer:
   git diff --cached --name-only
   Bloquear: backend/data/, .env, *.sqlite, *.sqlite3, *.db, arquivos de campanha.

4. Conferir nao rastreados que deveriam estar no .gitignore
   git status --porcelain

5. Preparar e mostrar antes de commitar
   git add .
   git status
   Mostrar o que sera commitado e confirmar com o usuario.

6. Commitar
   git commit -m "mensagem"

7. Confirmar
   git log --oneline -3

## Saida esperada

## Commit preparado
- pytest: PASS X/Y
- npm run build: PASS
- Mensagem: feat: ...
- Arquivos: X alterados, Y adicionados
- Dados sensiveis no stage: nenhum
- Commit: [hash curto]

Push NAO realizado. Faca manualmente quando aprovar:
git push origin <branch>

## Nunca

- Nunca git push
- Nunca commitar com teste falhando ou build quebrado
- Nunca commitar backend/data/ ou .env