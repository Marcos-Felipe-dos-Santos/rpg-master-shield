# RPG Master Shield â€” Plano de Fases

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

## Fase 1.4.1 â€” Ambiente + Limpeza + Contexto

**Branch:** `chore/phase-1.4.1-env-cleanup`  Â·  **Commit:** `chore:`

Objetivo: deixar o projeto executavel no Python 3.13, com a suite verde,
sem ruido no git e com contexto formal no repo.

- [ ] Recriar venv no Python 3.13 (feito pelo usuario no terminal â€” ver abaixo)
- [ ] Confirmar `pip install -e ".[dev]"` no 3.13
- [ ] Rodar e confirmar 119 testes verdes no 3.13
- [ ] Bumpar dependencia SOMENTE se quebrar no 3.13 (evitar churn)
- [ ] `git rm -r --cached .VSCodeCounter/` + adicionar ao .gitignore
- [ ] Commitar CLAUDE.md + docs/phases.md (plantados via PowerShell)

Criterio: `pytest` verde no 3.13, working tree limpa, `.VSCodeCounter/` fora do git.

---

## Fase 1.4.2 â€” Seguranca

**Branch:** `fix/phase-1.4.2-map-security`  Â·  **Commit:** `fix:`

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

## Fase 2.0a — Backend CampaignMap (CONCLUIDA)

**Branch:** `feat/phase-2.0a-campaign-map-backend`  ·  **Commit:** `feat:`

- [x] Slug allowlist Unicode-aware (`unicodedata.category == Ll`) em `get_campaign_dir()`
- [x] NUL byte bloqueado explicitamente em `get_map` e `upload_map`
- [x] Entidade `CampaignMap` (id, name, image_path, original_filename, mime_type, width, height, is_active, timestamps)
- [x] `MapPin.map_image` removido; `map_id: int | None` + coords normalizadas 0-1
- [x] Apenas 1 mapa ativo por campanha (ativar um desativa os outros)
- [x] Bloquear delete de mapa com pins vinculados -> 409
- [x] Endpoints: POST/GET /maps, GET /maps/active, POST /maps/{id}/activate, DELETE /maps/{id}
- [x] GET /maps/pins?map_id={id} filtragem por mapa
- [x] Arquivo movido para GET /maps/files/{filename} (evita conflito com {map_id})
- [x] seed_demo idempotente cria CampaignMap + pin normalizado
- [x] 194 testes verdes (119 anteriores + 17 novos + 5 ajustados)

---

## Fase 2.0b — Frontend do Mapa (PROXIMA)

**Branch:** `feat/phase-2.0b-campaign-map-frontend`  ·  **Commit:** `feat:`

Contratos quebrados pelo 2.0a que o frontend deve consumir:

1. `MapPin.map_image` removido -> usar `map_id: number | null`
   - `src/types/index.ts:8`: trocar `map_image: string` por `map_id: number | null`
2. Pin x/y agora 0-1 (antes pixels 0-600/0-400)
   - `MapView.tsx:83` `style={{ left: pin.x, top: pin.y }}` -> `left: pin.x * 100 + "%", top: pin.y * 100 + "%"`
   - `MapView.tsx:28-36` handleClick envia px brutos -> normalizar dividindo por width/height do container
3. `GET /campaigns/{id}/maps` retorna `CampaignMapRead[]`, nao `{filename, size}[]`
4. Arquivo de imagem: `/maps/{filename}` -> `/maps/files/{filename}`

Escopo:
- [ ] Atualizar `types/index.ts` (MapPin + novo CampaignMap type)
- [ ] `MapView.tsx`: normalizar coords no click, exibir pins em % do container
- [ ] Seletor de mapa ativo (dropdown de CampaignMaps)
- [ ] Exibir imagem do mapa ativo via `/maps/files/{image_path}`
- [ ] Upload integrado ao CampaignMapCreate

NAO fazer na 2.0b: Leaflet, VTT, fog of war, player view, IA.
---

## Futuro (resumo)

- 2.1 Azgaar JSON importer (burgs/cities/markers -> notas/pins, preserva azgaar_id)
- 3.0 Timeline (mesa / mundo / segredos) + consequencias
- 4.0 Painel do mestre avancado (modo sessao)
- 5.0 Player view (mundo sem spoilers)