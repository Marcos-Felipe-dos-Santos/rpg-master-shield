# ============================================================
#  Fase 1.4 — planta CLAUDE.md + docs/phases.md + ajusta .gitignore
#  Conteudo baseado na AUDITORIA REAL do codigo (nao na doc antiga).
#  UTF-8 sem BOM.
#
#  Uso: cole no PowerShell, ou:
#    powershell -ExecutionPolicy Bypass -File .\setup-fase-1.4.ps1
# ============================================================

$root = "E:\projetos\RPG Master Shield"

function Write-File {
    param([string]$Path, [string]$Content)
    $dir = Split-Path $Path -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $utf8NoBom = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($Path, $Content, $utf8NoBom)
    Write-Host "  criado/atualizado: $Path" -ForegroundColor Green
}

# ---------- CLAUDE.md ----------
$claude = @'
# RPG Master Shield / Escudo do Mestre

App local-first (single-user) para mestres de RPG organizarem campanhas:
notas Markdown, mapa com pins, sessoes, segredos, faccoes, relogios de ameaca,
tabelas de improviso e log de eventos. Cada campanha e isolada.

## Stack (REAL — auditada em 2026-06-14)

### Backend
- Python 3.13 (o venv antigo apontava para 3.11/usuario errado — recriar)
- FastAPI >= 0.115.0
- SQLModel >= 0.0.22 (sobre SQLAlchemy + Pydantic v2)
- SQLite — UM arquivo `campaign.sqlite` por campanha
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
  repositories/  # __init__.py VAZIO — layer NAO implementado (doc diverge)
backend/data/    # DADOS DO USUARIO — nunca commitar/sobrescrever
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

## Dados Sensiveis — NAO LER / NAO COMMITAR

- `backend/data/**` (SQLite, notas, mapas de campanha do usuario)
- `.env`, `.env.*`

## Gargalos Conhecidos (priorizados)

### SEGURANCA (corrigir na Fase 1.4.2 — bloqueia 2.0)
1. PATH TRAVERSAL em GET /api/campaigns/{id}/maps/{filename} (maps.py)
   filename usado direto na path -> le SQLite de outra campanha com ../../
2. UPLOAD sem validacao em POST /api/campaigns/{id}/maps/upload (maps.py)
   sem whitelist de extensao, sem limite de tamanho, filename direto na path

### AMBIENTE (corrigir na Fase 1.4.1)
3. venv quebrado (apontava p/ C:\Users\marco e Python 3.11) — recriar no 3.13
4. .VSCodeCounter/ rastreado no git (9 arquivos de ruido) — remover

### DIVERGENCIA DOC vs CODIGO
5. repositories/__init__.py vazio vs architecture.md que descreve o layer
6. README diz 117 testes; real e 119
7. Mapa documentado como canvas; real e <div> 600x400 com pins absolutos

### DIVIDA DE MIGRACAO (Fase 2.0)
8. Pins em pixel absoluto -> normalizar para 0-1 (decisao aprovada)
9. map_image:str -> criar entidade CampaignMap + FK map_id (decisao aprovada)

### TESTES
10. test_pins.py: 4 testes para 5 endpoints — ampliar antes de mexer no modelo
11. Frontend sem nenhum teste automatizado

## Fase Atual

**1.4 — Saneamento** (antes da 2.0). Ver docs/phases.md.

## O Que Este Projeto NAO E

Nao e VTT (sem token/grid/fog visual). Nao e char builder. Nao substitui o
Azgaar (Azgaar edita geografia; este app edita campanha). Nao e biblioteca
completa de D&D (so SRD). Nao e multiplayer/cloud.
'@
Write-File "$root\CLAUDE.md" $claude

# ---------- docs/phases.md ----------
$phases = @'
# RPG Master Shield — Plano de Fases

Cada fase = 1 branch + PR + merge + tag. Baseado na auditoria de 2026-06-14.

| Fase   | Nome                              | Status        | Tag     |
|--------|-----------------------------------|---------------|---------|
| 1.0-1.3| MVP Escudo do Mestre              | Concluido     | (sem tag)|
| 1.3.1  | QA de fluidez em sessao           | Aprovado      | -       |
| 1.4.1  | Ambiente + Limpeza + Contexto     | EM ANDAMENTO  | -       |
| 1.4.2  | Seguranca (path traversal+upload) | Proxima       | -       |
| 2.0    | CampaignMap + coords normalizadas | Bloqueada     | -       |
| 2.1    | Azgaar JSON importer              | Planejada     | -       |
| 3.0    | Timeline e bastidores             | Planejada     | -       |

> A v0.1.0 nunca recebeu tag git. Sera criada ao fim da 1.4.2 (estado estavel + seguro).

---

## Fase 1.4.1 — Ambiente + Limpeza + Contexto

**Branch:** `chore/phase-1.4.1-env-cleanup`  ·  **Commit:** `chore:`

Objetivo: deixar o projeto executavel no Python 3.13, com a suite verde,
sem ruido no git e com contexto formal no repo.

- [ ] Recriar venv no Python 3.13 (feito pelo usuario no terminal — ver abaixo)
- [ ] Confirmar `pip install -e ".[dev]"` no 3.13
- [ ] Rodar e confirmar 119 testes verdes no 3.13
- [ ] Bumpar dependencia SOMENTE se quebrar no 3.13 (evitar churn)
- [ ] `git rm -r --cached .VSCodeCounter/` + adicionar ao .gitignore
- [ ] Commitar CLAUDE.md + docs/phases.md (plantados via PowerShell)

Criterio: `pytest` verde no 3.13, working tree limpa, `.VSCodeCounter/` fora do git.

---

## Fase 1.4.2 — Seguranca

**Branch:** `fix/phase-1.4.2-map-security`  ·  **Commit:** `fix:`

Objetivo: fechar as duas falhas que violam o isolamento de campanha, com
teste de baseline (xfail) provando a vulnerabilidade ANTES da correcao.

- [ ] Baseline: teste de path traversal que FALHA hoje (xfail capturando o bug)
- [ ] Baseline: teste de upload malicioso que FALHA hoje (xfail)
- [ ] Corrigir GET /maps/{filename}: validar `Path(filename).name == filename`,
      resolver dentro de maps_dir, 400/404 em traversal
- [ ] Corrigir POST /maps/upload: whitelist (.png/.jpg/.jpeg/.webp/.svg),
      limite de tamanho (~20MB), sanitizar filename
- [ ] xfail vira verde -> remover marcador
- [ ] Ampliar test_pins.py (4 -> cobrir os 5 endpoints) se couber
- [ ] review-diff OBRIGATORIO (toca routers + seguranca)
- [ ] Ao final: tag `v0.1.0` (primeiro estado estavel e seguro)

Criterio: traversal e upload malicioso bloqueados e cobertos por teste; 119+ verdes.

---

## Fase 2.0 — CampaignMap + Coordenadas Normalizadas

**Branch:** `feat/phase-2.0-campaign-map`  ·  **Commit:** `feat:`

Decisoes aprovadas pelo usuario:
- Coordenadas de pin: PIXELS -> NORMALIZADAS (0-1)
- Criar entidade `CampaignMap` com FK `map_id`; migrar pins "default"

Escopo:
- [ ] Entidade CampaignMap (id, name, image_path, mime_type, is_active, w, h, timestamps)
- [ ] Migracao: por campanha, criar CampaignMap(name="default", is_active=True)
      e religar MapPin.map_image -> map_id
- [ ] Migracao de coords: x,y px (base 600x400) -> x,y em 0-1
- [ ] Apenas 1 mapa ativo por campanha (ativar um desativa os outros)
- [ ] Bloquear delete de mapa que tem pins
- [ ] Endpoints: listar/ativar/deletar mapas; pins filtraveis por map_id
- [ ] Frontend: exibir imagem real, pins via left/top em %, vincular a nota
- [ ] Testes para migracao + isolamento + ativacao

NAO fazer na 2.0: parser JSON do Azgaar (fica 2.1), Leaflet, VTT, player view, IA.

---

## Futuro (resumo)

- 2.1 Azgaar JSON importer (burgs/cities/markers -> notas/pins, preserva azgaar_id)
- 3.0 Timeline (mesa / mundo / segredos) + consequencias
- 4.0 Painel do mestre avancado (modo sessao)
- 5.0 Player view (mundo sem spoilers)
'@
Write-File "$root\docs\phases.md" $phases

# ---------- .gitignore: garantir .VSCodeCounter/ ----------
$gi = "$root\.gitignore"
if (Test-Path $gi) {
    $content = Get-Content $gi -Raw
    if ($content -notmatch '\.VSCodeCounter') {
        Add-Content -Path $gi -Value "`n# Ruido de ferramenta de contagem`n.VSCodeCounter/"
        Write-Host "  .gitignore: adicionado .VSCodeCounter/" -ForegroundColor Green
    } else {
        Write-Host "  .gitignore: .VSCodeCounter/ ja presente" -ForegroundColor Gray
    }
} else {
    Write-Host "  AVISO: .gitignore nao encontrado na raiz" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Pronto. CLAUDE.md e docs/phases.md plantados." -ForegroundColor Cyan
