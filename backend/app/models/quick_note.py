from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel

def _now():
    return datetime.now(timezone.utc)

QUICK_NOTE_TYPES = ("note", "event", "npc", "location", "consequence", "todo")

class QuickNote(SQLModel, table=True):
    __tablename__ = "quick_notes"
    id: int | None = Field(default=None, primary_key=True)
    session_id: int
    content: str = ""
    type: str = "note"
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)

class QuickNoteCreate(BaseModel):
    content: str
    type: str = "note"

class QuickNoteUpdate(BaseModel):
    content: str | None = None
    type: str | None = None
