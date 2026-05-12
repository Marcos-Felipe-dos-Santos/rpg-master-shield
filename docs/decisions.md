# Architecture Decision Records

## ADR-001: Per-campaign SQLite databases

Each campaign gets its own SQLite file. This ensures full isolation and makes backup/export trivial (copy the directory).

## ADR-002: Markdown files as note source of truth

Notes are stored as `.md` files with YAML frontmatter, not in SQLite. This keeps them human-readable, version-controllable, and compatible with editors like Obsidian.

## ADR-003: No eval in dice roller

Dice notation is parsed with regex and rolled with `random.randint`. No `eval()` or `exec()` is ever used.

## ADR-004: Slug-based campaign identification

Campaigns are identified by URL-safe slugs derived from their names. Slugs are used in directory paths and API URLs.

## ADR-005: Simple 2D canvas for maps (MVP)

The MVP uses an HTML Canvas for map display. Leaflet integration is deferred to the backlog.

## ADR-006: No authentication

The app is local-only. No login, no tokens, no sessions. All data is accessible to whoever runs the server.

## ADR-007: TailwindCSS for styling

TailwindCSS v4 is used for rapid UI development with utility classes.

## ADR-008: Unicode-preserving slugs

Slugs preserve Unicode word characters (accents like á, ã, ç). This is intentional for Portuguese support — filenames like `coração-da-floresta.md` are more readable than `coracao-da-floresta.md`. The `slugify()` function strips non-word characters but keeps `\w` (which includes Unicode letters).

## ADR-009: Per-campaign SQLite isolation verified

Phase 1.1 added explicit isolation tests confirming that no entity (notes, pins, secrets, scenes, tables, dice history, sessions) leaks between campaigns. Each campaign's SQLite database is completely independent.
