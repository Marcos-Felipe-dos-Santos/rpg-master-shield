from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import campaigns, notes, maps, sessions, secrets, scenes, dice, tables
from app.api import event_log, threat_clocks, factions

app = FastAPI(title="RPG Master Shield", version="0.2.0", description="Local-first RPG campaign manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(campaigns.router, prefix="/api")
app.include_router(notes.router, prefix="/api")
app.include_router(maps.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(secrets.router, prefix="/api")
app.include_router(scenes.router, prefix="/api")
app.include_router(dice.router, prefix="/api")
app.include_router(tables.router, prefix="/api")
app.include_router(event_log.router, prefix="/api")
app.include_router(threat_clocks.router, prefix="/api")
app.include_router(factions.router, prefix="/api")


@app.get("/")
def root():
    return {"status": "ok", "app": "RPG Master Shield", "version": "0.2.0"}
