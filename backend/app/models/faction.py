from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel

def _now():
    return datetime.now(timezone.utc)

FACTION_STATUSES = ("active", "neutral", "hostile", "allied", "hidden", "archived")
REP_LABELS = {-5: "enemy", -4: "hostile", -3: "hostile", -2: "suspicious", -1: "suspicious",
              0: "neutral", 1: "friendly", 2: "friendly", 3: "allied", 4: "allied", 5: "allied"}

class Faction(SQLModel, table=True):
    __tablename__ = "factions"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str = ""
    goal: str = ""
    status: str = "active"
    visibility: str = "visible"
    linked_note_id: int | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)

class FactionReputation(SQLModel, table=True):
    __tablename__ = "faction_reputations"
    id: int | None = Field(default=None, primary_key=True)
    faction_id: int
    value: int = 0
    label: str = "neutral"
    notes: str = ""
    updated_at: datetime = Field(default_factory=_now)

class FactionCreate(BaseModel):
    name: str
    description: str = ""
    goal: str = ""
    status: str = "active"
    visibility: str = "visible"
    linked_note_id: int | None = None

class FactionUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    goal: str | None = None
    status: str | None = None
    visibility: str | None = None
    linked_note_id: int | None = None

class ReputationUpdate(BaseModel):
    value: int
    notes: str = ""
