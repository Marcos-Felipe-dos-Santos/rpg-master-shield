# Backlog — RPG Master Shield

## Security Follow-ups (from Phase 1.4.2 review)

- [x] **campaign_id traversal validation** — allowlist Unicode-aware em `get_campaign_dir()` (fase 2.0a)
- [x] **NUL byte em filename** — bloqueado explicitamente em `get_map` e `upload_map` (fase 2.0a)
- [ ] **SVG decision record** — se o app ganhar modo compartilhado/export, re-avaliar aceitar SVG (risco XSS em contexto multi-usuário)

## Migration Debt

- [ ] **migrate_2_0a.py** — Campanhas criadas antes da 2.0a têm `map_pins.map_image` (coluna removida) e coords em pixels. Script de migração deve: (a) `ALTER TABLE map_pins ADD COLUMN map_id INTEGER`; (b) criar `CampaignMap(name="default", is_active=True)` por campanha; (c) atualizar pins legados com `map_id=<default.id>` e normalizar `x/=600, y/=400`. Zero-impacto agora (backend/data/ vazia), mas necessário antes de distribuir v2.0 a usuários com dados pré-existentes.

## Future Features

- [ ] UI micro-animations (e.g. dice rolling, threat clock advancing)
- [ ] Azgaar Fantasy Map Generator import/export
- [ ] Leaflet-based interactive map (replace canvas)
- [ ] AI-powered note generation
- [ ] Player view (read-only shared view)
- [ ] Multiplayer/real-time collaboration
- [ ] Full character sheets
- [ ] Combat tracker with initiative
- [ ] CodeMirror/Monaco markdown editor
- [ ] Note templates
- [ ] Note graph visualization
- [ ] Tag-based filtering
- [ ] Map layers and fog of war
- [ ] Image upload for assets
- [ ] Session timer
- [ ] NPC generator
- [ ] Encounter builder
- [ ] Calendar/timeline system
- [ ] Export campaign to PDF
- [ ] Import/export campaign as ZIP
- [ ] Plugin system
- [ ] Mobile responsive layout
- [ ] Dark/light theme toggle
- [ ] Drag-and-drop scene ordering
- [ ] Dice roll sharing
- [ ] Sound/ambiance player
