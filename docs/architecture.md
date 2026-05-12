# Architecture — RPG Master Shield

## Overview

Local-first architecture: all data stays on the user's machine.

## Data Flow

```
Browser (React) → HTTP REST → FastAPI → SQLite + Markdown files
```

## Storage Strategy

- **Markdown files** = human-readable source of truth for notes
- **SQLite** = structured data (pins, sessions, secrets, scenes, tables, dice history)
- **YAML** = campaign metadata (campaign.yml)
- **Each campaign** gets its own isolated directory with its own database

## Campaign Directory Structure

```
data/campaigns/{slug}/
├── campaign.yml
├── campaign.sqlite
├── notes/
│   ├── locations/
│   ├── npcs/
│   ├── factions/
│   ├── sessions/
│   ├── secrets/
│   ├── scenes/
│   └── tables/
├── maps/
└── assets/
```

## Backend Layers

1. **API** (FastAPI routers) — HTTP interface, validation
2. **Services** — business logic, orchestration
3. **Repositories** — data access (SQLModel + file I/O)
4. **Core** — config, database engine management

## Frontend Architecture

- React with feature-based directory structure
- Each feature module is self-contained
- Shared API client in `lib/api.ts`
- Shared types in `types/`
