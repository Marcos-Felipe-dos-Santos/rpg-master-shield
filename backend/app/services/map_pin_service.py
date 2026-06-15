"""Map pin service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.map_pin import MapPin, MapPinCreate, MapPinUpdate


def _session(slug: str):
    return Session(get_engine(slug))


def create_pin(campaign: str, data: MapPinCreate) -> MapPin:
    with _session(campaign) as s:
        pin = MapPin(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(pin)
        s.commit()
        s.refresh(pin)
        return pin


def list_pins(campaign: str, visible_only: bool = False, map_id: int | None = None) -> list[MapPin]:
    with _session(campaign) as s:
        q = select(MapPin)
        if visible_only:
            q = q.where(MapPin.visible == True)  # noqa: E712
        if map_id is not None:
            q = q.where(MapPin.map_id == map_id)
        return list(s.exec(q).all())


def get_pin(campaign: str, pin_id: int) -> MapPin:
    with _session(campaign) as s:
        pin = s.get(MapPin, pin_id)
        if not pin:
            raise FileNotFoundError(f"Pin {pin_id} not found")
        return pin


def update_pin(campaign: str, pin_id: int, data: MapPinUpdate) -> MapPin:
    with _session(campaign) as s:
        pin = s.get(MapPin, pin_id)
        if not pin:
            raise FileNotFoundError(f"Pin {pin_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(pin, k, v)
        pin.updated_at = datetime.now(timezone.utc)
        s.add(pin)
        s.commit()
        s.refresh(pin)
        return pin


def delete_pin(campaign: str, pin_id: int) -> bool:
    with _session(campaign) as s:
        pin = s.get(MapPin, pin_id)
        if not pin:
            raise FileNotFoundError(f"Pin {pin_id} not found")
        s.delete(pin)
        s.commit()
        return True
