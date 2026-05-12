from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


SESSION_STATUSES = ("planned", "active", "in_progress", "completed", "archived")


class GameSession(SQLModel, table=True):
    __tablename__ = "sessions"
    id: int | None = Field(default=None, primary_key=True)
    number: int
    title: str
    date: str | None = None
    summary: str = ""
    notes: str = ""
    status: str = "planned"
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class SessionCreate(BaseModel):
    title: str
    number: int
    date: str | None = None
    summary: str = ""
    notes: str = ""
    status: str = "planned"


class SessionUpdate(BaseModel):
    title: str | None = None
    number: int | None = None
    date: str | None = None
    summary: str | None = None
    notes: str | None = None
    status: str | None = None
