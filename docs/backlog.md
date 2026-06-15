# Backlog — RPG Master Shield

## Security Follow-ups (from Phase 1.4.2 review)

- [ ] **campaign_id traversal validation** — `get_campaign_dir()` ou `Depends` central que rejeite slugs fora de `^[a-z0-9-]+$`; afeta os 11 routers (sistêmico, não só maps)
- [ ] **NUL byte em filename** — bloquear `\x00` explicitamente em `get_map` e `upload_map` antes de chegar ao OS (Windows rejeita, mas defesa explícita é preferível)
- [ ] **SVG decision record** — se o app ganhar modo compartilhado/export, re-avaliar aceitar SVG (risco XSS em contexto multi-usuário)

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
