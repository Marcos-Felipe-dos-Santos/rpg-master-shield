# RPG Master Shield / Escudo do Mestre

App local-first (single-user) para mestres de RPG organizarem campanhas:
notas Markdown, mapa com pins, sessoes, segredos, faccoes, relogios de ameaca,
tabelas de improviso e log de eventos. Cada campanha e isolada.

## Stack (REAL â€” auditada em 2026-06-14)

### Backend
- Python 3.13 (o venv antigo apontava para 3.11/usuario errado â€” recriar)
- FastAPI >= 0.115.0
- SQLModel >= 0.0.22 (sobre SQLAlchemy + Pydantic v2)
- SQLite â€” UM arquivo `campaign.sqlite` por campanha
- pyyaml, python-frontmatter, python-multipart
- Testes: pytest >= 8.0, httpx >= 0.27.0
- 73 arquivos .py, 119 funcoes de teste em 14 arquivos

### Frontend
- React 19.2 + TypeScript 6.0
- Vite 8 + TailwindCSS 4.3 (via @tailwindcss/vite)
- Sem test runner (sem vitest/jest)
- HTTP: fetch nativo, BASE = '/api' (sem axios)
- 19 arquivos .ts/.tsx

## Comandos

```
# Backend (na pasta backend/)
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest tests/ -v -p no:tmpdir
uvicorn app.main:app --reload --port 8000
python -m app.scripts.seed_demo      # campanha demo "Mares de Cinzas"

# Frontend (na pasta frontend/)
npm install
npm run dev        # :5173
npm run build      # type-check + bundle
npm run lint
```

## Arquitetura (REAL)

```
backend/app/
  main.py
  models/        # 10 entidades SQLModel (ver abaixo)
  routers/       # 11 routers, ~61 endpoints
  services/
  schemas/       # Pydantic
  scripts/       # seed_demo.py
  repositories/  # __init__.py VAZIO â€” layer NAO implementado (doc diverge)
backend/data/    # DADOS DO USUARIO â€” nunca commitar/sobrescrever
  campaigns/<slug>/
    campaign.yml         # CampaignMeta (YAML, nao e tabela)
    campaign.sqlite
    notes/*.md           # frontmatter YAML
    maps/                # imagens uploadadas
frontend/src/
  features/  campaigns, dice, map, notes, scenes, search, secrets, session, tables
  api.ts     # fetch, BASE='/api'
```

### Entidades (table=True)
MapPin, NoteIndex, Secret, Scene, GameSession, EventLog, Faction,
FactionReputation, ThreatClock, QuickTable+QuickTableEntry.
CampaignMeta vive em campaign.yml (nao e tabela).

## Principios Inegociaveis

1. Local-first, single-user. Dados nunca saem da maquina.
2. Banco/storage + arquivos .md = fonte de verdade. JSON/CSV/projecoes = derivados.
3. `backend/data/` e imutavel para automacao: nunca apagar, sobrescrever ou commitar.
4. Cada campanha e isolada (diretorio + SQLite + notas proprios). Isolamento e sagrado.
5. Visibilidade mestre/jogador preservada em toda entidade narrativa.
6. Conventional Commits (feat/fix/refactor/chore/docs/test), em ingles.
7. Nunca `git push` sem aprovacao explicita.
8. Testes + build verdes antes de qualquer commit.
9. Escopo da fase atual (docs/phases.md) e lei. Sem creep.
10. Conteudo D&D apenas do SRD (CC-BY-4.0). Nunca copiar livros oficiais.

## Regras de Negocio (REAL)

- Secret.status: hidden -> rumor -> partial -> revealed -> resolved
- Scene.status: ciclo de estados (preparada/usada/adiada/descartada)
- FactionReputation.value: faixa -5 a +5
- ThreatClock: current_value / max_value
- MapPin: x,y sao PIXELS ABSOLUTOS (canvas 600x400); visible:bool;
  map_image:str="default" (NAO e FK)
- Notas: arquivo .md em notes/, com frontmatter; links [[Nome]] geram backlinks

## Dados Sensiveis â€” NAO LER / NAO COMMITAR

- `backend/data/**` (SQLite, notas, mapas de campanha do usuario)
- `.env`, `.env.*`

## Gargalos Conhecidos (priorizados)

### SEGURANCA (corrigir na Fase 1.4.2 â€” bloqueia 2.0)
1. PATH TRAVERSAL em GET /api/campaigns/{id}/maps/{filename} (maps.py)
   filename usado direto na path -> le SQLite de outra campanha com ../../
2. UPLOAD sem validacao em POST /api/campaigns/{id}/maps/upload (maps.py)
   sem whitelist de extensao, sem limite de tamanho, filename direto na path

### AMBIENTE (corrigir na Fase 1.4.1)
3. venv quebrado (apontava p/ C:\Users\marco e Python 3.11) â€” recriar no 3.13
4. .VSCodeCounter/ rastreado no git (9 arquivos de ruido) â€” remover

### DIVERGENCIA DOC vs CODIGO
5. repositories/__init__.py vazio vs architecture.md que descreve o layer
6. README diz 117 testes; real e 119
7. Mapa documentado como canvas; real e <div> 600x400 com pins absolutos

### DIVIDA DE MIGRACAO (Fase 2.0)
8. Pins em pixel absoluto -> normalizar para 0-1 (decisao aprovada)
9. map_image:str -> criar entidade CampaignMap + FK map_id (decisao aprovada)

### TESTES
10. test_pins.py: 4 testes para 5 endpoints â€” ampliar antes de mexer no modelo
11. Frontend sem nenhum teste automatizado

## Fase Atual

**1.4 â€” Saneamento** (antes da 2.0). Ver docs/phases.md.

## O Que Este Projeto NAO E

Nao e VTT (sem token/grid/fog visual). Nao e char builder. Nao substitui o
Azgaar (Azgaar edita geografia; este app edita campanha). Nao e biblioteca
completa de D&D (so SRD). Nao e multiplayer/cloud.