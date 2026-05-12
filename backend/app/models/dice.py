from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


class DiceRoll(SQLModel, table=True):
    __tablename__ = "dice_rolls"
    id: int | None = Field(default=None, primary_key=True)
    expression: str
    mode: str = "normal"
    rolls: str = "[]"
    modifier: int = 0
    total: int = 0
    details: str = ""
    created_at: datetime = Field(default_factory=_now)


class DiceRollRequest(BaseModel):
    expression: str
    mode: str = "normal"


class DiceRollResponse(BaseModel):
    id: int
    expression: str
    mode: str
    rolls: list[int]
    modifier: int
    total: int
    details: dict | None = None
    created_at: str
