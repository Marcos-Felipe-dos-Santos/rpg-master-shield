from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel

def _now():
    return datetime.now(timezone.utc)

EVENT_TYPES = ("session_event", "dice_roll", "secret_revealed", "scene_used",
               "faction_change", "threat_clock_advanced", "manual")

class EventLog(SQLModel, table=True):
    __tablename__ = "event_log"
    id: int | None = Field(default=None, primary_key=True)
    session_id: int | None = None
    title: str
    description: str = ""
    event_type: str = "manual"
    created_at: datetime = Field(default_factory=_now)

class EventLogCreate(BaseModel):
    session_id: int | None = None
    title: str
    description: str = ""
    event_type: str = "manual"
