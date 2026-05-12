from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


class QuickTable(SQLModel, table=True):
    __tablename__ = "quick_tables"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str = ""
    dice_expression: str | None = None
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class QuickTableEntry(SQLModel, table=True):
    __tablename__ = "quick_table_entries"
    id: int | None = Field(default=None, primary_key=True)
    table_id: int = Field(foreign_key="quick_tables.id")
    min_val: int = 1
    max_val: int = 1
    text: str = ""
    weight: int = 1


class TableCreate(BaseModel):
    name: str
    description: str = ""
    dice_expression: str | None = None
    entries: list[dict] = []


class TableEntryData(BaseModel):
    min_val: int = 1
    max_val: int = 1
    text: str = ""
    weight: int = 1
