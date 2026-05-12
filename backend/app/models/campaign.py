from pydantic import BaseModel
from datetime import datetime


class CampaignMeta(BaseModel):
    name: str
    slug: str
    description: str = ""
    system: str = "D&D 5e"
    created_at: str = ""
    updated_at: str = ""


class CampaignCreate(BaseModel):
    name: str
    description: str = ""
    system: str = "D&D 5e"


class CampaignUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    system: str | None = None
