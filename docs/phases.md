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

## Fase 2.0 â€” CampaignMap + Coordenadas Normalizadas

**Branch:** `feat/phase-2.0-campaign-map`  Â·  **Commit:** `feat:`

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