from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from pydantic import BaseModel


def _now():
    return datetime.now(timezone.utc)


class CampaignMap(SQLModel, table=True):
    __tablename__ = "campaign_maps"
    id: int | None = Field(default=None, primary_key=True)
    name: str
    image_path: str
    original_filename: str | None = None
    mime_type: str | None = None
    width: int | None = None
    height: int | None = None
    # Only one map per campaign should have is_active=True.
    is_active: bool = False
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)


class CampaignMapCreate(BaseModel):
    name: str
    image_path: str
    original_filename: str | None = None
    mime_type: str | None = None
    width: int | None = None
    height: int | None = None
    is_active: bool = False


class CampaignMapUpdate(BaseModel):
    name: str | None = None
    image_path: str | None = None
    original_filename: str | None = None
    mime_type: str | None = None
    width: int | None = None
    height: int | None = None
    is_active: bool | None = None


class CampaignMapRead(BaseModel):
    id: int
    name: str
    image_path: str
    original_filename: str | None
    mime_type: str | None
    width: int | None
    height: int | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
