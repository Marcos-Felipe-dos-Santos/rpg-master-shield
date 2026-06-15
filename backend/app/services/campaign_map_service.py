"""CampaignMap service — one active map per campaign, pins blocked from deletion."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from fastapi import HTTPException

from app.core.database import get_engine
from app.models.campaign_map import CampaignMap, CampaignMapCreate
from app.models.map_pin import MapPin


def _session(slug: str):
    return Session(get_engine(slug))


def create_map(campaign: str, data: CampaignMapCreate) -> CampaignMap:
    with _session(campaign) as s:
        if data.is_active:
            _deactivate_all(s)
        m = CampaignMap(**data.model_dump())
        s.add(m)
        s.commit()
        s.refresh(m)
        return m


def list_maps(campaign: str) -> list[CampaignMap]:
    with _session(campaign) as s:
        return list(s.exec(select(CampaignMap)).all())


def get_active_map(campaign: str) -> CampaignMap | None:
    with _session(campaign) as s:
        return s.exec(select(CampaignMap).where(CampaignMap.is_active == True)).first()  # noqa: E712


def activate_map(campaign: str, map_id: int) -> CampaignMap:
    with _session(campaign) as s:
        m = s.get(CampaignMap, map_id)
        if not m:
            raise HTTPException(404, "Map not found")
        _deactivate_all(s)
        m.is_active = True
        m.updated_at = datetime.now(timezone.utc)
        s.add(m)
        s.commit()
        s.refresh(m)
        return m


def delete_map(campaign: str, map_id: int) -> None:
    with _session(campaign) as s:
        m = s.get(CampaignMap, map_id)
        if not m:
            raise HTTPException(404, "Map not found")
        existing_pin = s.exec(select(MapPin).where(MapPin.map_id == map_id)).first()
        if existing_pin is not None:
            raise HTTPException(409, "Cannot delete map with linked pins")
        s.delete(m)
        s.commit()


def _deactivate_all(s: Session) -> None:
    for m in s.exec(select(CampaignMap).where(CampaignMap.is_active == True)).all():  # noqa: E712
        m.is_active = False
        m.updated_at = datetime.now(timezone.utc)
        s.add(m)
