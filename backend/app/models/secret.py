from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


SECRET_STATUSES = ("hidden", "rumor", "partial", "revealed", "resolved")


class Secret(SQLModel, table=True):
    __tablename__ = "secrets"
    id: int | None = Field(default=None, primary_key=True)
    title: str
    content: str = ""
    status: str = "hidden"
    linked_note_id: int | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class SecretCreate(BaseModel):
    title: str
    content: str = ""
    status: str = "hidden"
    linked_note_id: int | None = None


class SecretUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    status: str | None = None
    linked_note_id: int | None = None
