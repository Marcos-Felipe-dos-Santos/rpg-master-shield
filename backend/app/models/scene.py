from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


SCENE_STATUSES = ("prepared", "used", "delayed", "discarded")


class Scene(SQLModel, table=True):
    __tablename__ = "scenes"
    id: int | None = Field(default=None, primary_key=True)
    title: str
    content: str = ""
    location: str = ""
    status: str = "prepared"
    session_id: int | None = None
    linked_note_id: int | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class SceneCreate(BaseModel):
    title: str
    content: str = ""
    location: str = ""
    status: str = "prepared"
    session_id: int | None = None
    linked_note_id: int | None = None


class SceneUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    location: str | None = None
    status: str | None = None
    session_id: int | None = None
    linked_note_id: int | None = None
