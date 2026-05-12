# RPG Master Shield / Escudo do Mestre

App local-first para mestres de RPG organizarem campanhas com notas Markdown, mapas, dados e muito mais.

## Stack

- **Backend:** FastAPI + SQLModel + SQLite
- **Frontend:** React + TypeScript + Vite + TailwindCSS v4
- **Notas:** Arquivos `.md` com frontmatter YAML
- **Testes:** pytest (117 testes)

## Como Rodar

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse http://localhost:5173

### Testes

```bash
cd backend
.venv\Scripts\activate
pytest tests/ -v -p no:tmpdir
```

### Demo (opcional)

Popula uma campanha pirata de exemplo:

```bash
cd backend
.venv\Scripts\activate
python -m app.scripts.seed_demo
```

## Onde os dados ficam salvos

Todos os dados ficam em `backend/data/campaigns/<slug-da-campanha>/`:

```
backend/data/campaigns/marés-de-cinzas/
├── campaign.yml          # metadados da campanha
├── campaign.sqlite       # banco SQLite (pins, sessões, segredos, cenas, dados, tabelas)
├── notes/                # arquivos .md das notas
│   ├── clayhost.md
│   └── ...
├── maps/                 # imagens de mapa (upload manual)
└── assets/               # outros arquivos
```

## Como resetar dados locais

Para apagar todos os dados e recomeçar:

```bash
# Remove todas as campanhas
rm -rf backend/data/campaigns/

# Ou remove apenas uma campanha específica
rm -rf backend/data/campaigns/nome-da-campanha/
```

## Funcionalidades do MVP

- ✅ Múltiplas campanhas isoladas
- ✅ Notas Markdown com frontmatter YAML
- ✅ Links wiki `[[Nome da Nota]]` com detecção automática
- ✅ Backlinks entre notas
- ✅ Mapa 2D com pins clicáveis (cidade, dungeon, NPC, quest, localização)
- ✅ Painel de sessão com contadores e Escudo do Mestre (Dashboard 3 colunas)
- ✅ Event Log: histórico interativo automático da sessão (dados, notas, cenas, facções)
- ✅ Threat Clocks: relógios de ameaça com progresso visual
- ✅ Facções: tracking de reputação (-5 a +5) rápido
- ✅ Quick Notes: notas rascunho de sessão rápida
- ✅ Rolador de dados seguro (regex, sem eval)
- ✅ Vantagem e desvantagem
- ✅ Histórico de rolagens persistente
- ✅ Segredos com status (oculto → rumor → parcial → revelado → resolvido)
- ✅ Cenas com status (preparada → usada → adiada → descartada)
- ✅ Tabelas rápidas com rolagem ponderada
- ✅ UX com loading, erros, estados vazios e confirmações

## Limitações do MVP

- Mapa é canvas 2D simples (sem Leaflet/zoom)
- Editor de notas é `<textarea>` (sem syntax highlighting)
- Sem importação de Azgaar
- Sem IA
- Sem player view
- Sem autenticação
- Sem cloud/multiplayer
- Sem busca full-text
- Sem grafo de notas

Veja o [backlog completo](docs/backlog.md) para features planejadas.

## Documentação

- [MVP](docs/MVP.md) — escopo do MVP
- [Arquitetura](docs/architecture.md) — decisões de arquitetura
- [Walkthrough](docs/walkthrough.md) — teste manual com campanha pirata
- [Backlog](docs/backlog.md) — features futuras
- [Decisões](docs/decisions.md) — ADRs
