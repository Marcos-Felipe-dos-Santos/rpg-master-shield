from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel

def _now():
    return datetime.now(timezone.utc)

CLOCK_STATUSES = ("active", "paused", "completed", "failed", "archived")

class ThreatClock(SQLModel, table=True):
    __tablename__ = "threat_clocks"
    id: int | None = Field(default=None, primary_key=True)
    title: str
    description: str = ""
    current_value: int = 0
    max_value: int = 6
    status: str = "active"
    visibility: str = "visible"
    linked_note_id: int | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)

class ThreatClockCreate(BaseModel):
    title: str
    description: str = ""
    current_value: int = 0
    max_value: int = 6
    visibility: str = "visible"
    linked_note_id: int | None = None

class ThreatClockUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    visibility: str | None = None
    linked_note_id: int | None = None
