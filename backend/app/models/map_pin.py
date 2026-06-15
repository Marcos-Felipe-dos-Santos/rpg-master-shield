from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel, field_validator


def _now():
    return datetime.now(timezone.utc)


def _validate_coord(v: float | None) -> float | None:
    if v is not None and not (0.0 <= v <= 1.0):
        raise ValueError("Coordinate must be in [0.0, 1.0]")
    return v


class MapPin(SQLModel, table=True):
    __tablename__ = "map_pins"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    # Normalized coordinates: 0.0 = left/top edge, 1.0 = right/bottom edge.
    x: float
    y: float
    pin_type: str = "location"
    visible: bool = True
    linked_note_id: int | None = None
    description: str = ""
    map_id: int | None = None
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
    map_id: int | None = None

    @field_validator("x", "y")
    @classmethod
    def coord_in_range(cls, v: float) -> float:
        return _validate_coord(v)  # type: ignore[return-value]


class MapPinUpdate(BaseModel):
    name: str | None = None
    x: float | None = None
    y: float | None = None
    pin_type: str | None = None
    visible: bool | None = None
    linked_note_id: int | None = None
    description: str | None = None
    map_id: int | None = None

    @field_validator("x", "y")
    @classmethod
    def coord_in_range(cls, v: float | None) -> float | None:
        return _validate_coord(v)
