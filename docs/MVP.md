# MVP Scope — RPG Master Shield

## Implemented (Phase 1.0)

1. Campaign CRUD with isolated directory + SQLite per campaign
2. Markdown notes with YAML frontmatter
3. Wiki-link detection `[[Note Name]]`
4. Simple backlinks
5. Map pins with name, position, type, visibility, linked note
6. Session panel (CRUD + status)
7. Dice roller: d20, 1d20+5, 2d6+3, d100, advantage, disadvantage
8. Quick tables with weighted random rolls
9. Secrets with statuses: hidden, rumor, partial, revealed, resolved
10. Scenes with statuses: prepared, used, delayed, discarded

## Stabilization (Phase 1.1)

11. Persistence audit: all entities verified to survive restarts (8 tests)
12. Campaign isolation: verified no data leaks between campaigns (7 tests)
13. Markdown robustness: accents, spaces, multiple links, empty frontmatter (10 tests)
14. Dice roller robustness: all invalid inputs rejected with clear errors (18 tests)
15. Frontend UX: loading states, empty states, error messages, save confirmations
16. Demo seed script: `python -m app.scripts.seed_demo`
17. Walkthrough: `docs/walkthrough.md` com campanha pirata

## Real DM Screen (Phase 1.2)

18. Dashboard de Sessão em 3 colunas (Escudo do Mestre)
19. Sessão Ativa: painel focado no que está rolando agora
20. Quick Notes: notas rápidas exclusivas da sessão
21. Event Log: histórico interativo de ações, dados, cenas, facções e notas
22. Threat Clocks: relógios de ameaça (PbTA/Blades in the Dark style) integrados ao Event Log
23. Facções e Reputação: tracking de reputação de -5 a +5 com botões rápidos e integração no log

## Usabilidade e Velocidade (Phase 1.3)

24. Busca Global unificada: pesquisar por notas, facções, tabelas, cenas, segredos e relógios (Ctrl+K)
25. Command Palette: atalhos e busca em uma interface única para acesso rápido
26. Keyboard Shortcuts globais: suporte a atalhos para pular abas (ex. `Ctrl+Shift+D` para dados) e ações rápidas (ex. `Ctrl+Enter` para salvar)
27. Quick Note to Permanent Note: fluxo para transformar notas de sessão em registros definitivos (Markdown)
28. Event Log Filtering: filtros por limite de histórico (30, 50, 100) e categorias de evento (Sessão, Dados, etc.)
29. Ações Rápidas de Sessão: botões para pular para mapa, dados, notas e tabelas diretamente no painel ativo

## Not Implemented (by design)

See `backlog.md` for future features.
