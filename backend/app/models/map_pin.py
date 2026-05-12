from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


class MapPin(SQLModel, table=True):
    __tablename__ = "map_pins"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    x: float
    y: float
    pin_type: str = "location"
    visible: bool = True
    linked_note_id: int | None = None
    description: str = ""
    map_image: str = "default"
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class MapPinCreate(BaseModel):
    name: str
    x: float
    y: float
    pin_type: str = "location"
    visible: bool = True
    linked_note_id: int | None = None
    description: str = ""
    map_image: str = "default"


class MapPinUpdate(BaseModel):
    name: str | None = None
    x: float | None = None
    y: float | None = None
    pin_type: str | None = None
    visible: bool | None = None
    linked_note_id: int | None = None
    description: str | None = None
