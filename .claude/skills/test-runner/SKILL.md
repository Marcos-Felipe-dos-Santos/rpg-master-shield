---
name: test-runner
description: Use apos qualquer mudanca de codigo no RPG Master Shield para validar que nada quebrou. Roda pytest do backend e npm run build do frontend, e opcionalmente valida a idempotencia do seed_demo. Reporta contagem exata de testes e bloqueia avanco se algo falhar.
---

# test-runner

Executa testes apos cada mudanca significativa. Bloqueia commit se algo falhar.

## Backend (pytest)

cd backend
.venv\Scripts\activate
pytest tests/ -v -p no:tmpdir

## Frontend (type-check + build)

cd frontend
npm run build

## Seed demo â€” so quando relevante (idempotencia)

cd backend
.venv\Scripts\activate
python -m app.scripts.seed_demo
python -m app.scripts.seed_demo

Rodar duas vezes nao deve duplicar dados.

## Saida esperada

## Testes â€” [data]
### Backend
- Coletados: X | Passaram: X | Falharam: X | xfail: X | skip: X
- Detalhe de falha: [se houver]
### Frontend
- npm run build: PASS/FAIL
- Erros de tipo: [se houver]
### Seed demo (se rodado)
- 1a execucao: PASS/FAIL
- 2a execucao (idempotencia): PASS/FAIL
### Resultado: PASSOU / FALHOU

## Regras

- Qualquer teste falhando -> resultado FALHOU, nao prosseguir para commit
- Build falhando -> resultado FALHOU
- Reporte o output completo do erro
- Se um xfail novo passou, avise para remover o marcador xfail