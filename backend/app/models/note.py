from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


class NoteIndex(SQLModel, table=True):
    __tablename__ = "note_index"
    id: int | None = Field(default=None, primary_key=True)
    title: str
    slug: str = Field(index=True)
    category: str = "general"
    tags: str = "[]"
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class NoteCreate(BaseModel):
    title: str
    content: str = ""
    category: str = "general"
    tags: list[str] = []


class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    category: str | None = None
    tags: list[str] | None = None


class NoteResponse(BaseModel):
    id: int
    title: str
    slug: str
    category: str
    tags: list[str]
    content: str
    links: list[str]
    created_at: str
    updated_at: str
