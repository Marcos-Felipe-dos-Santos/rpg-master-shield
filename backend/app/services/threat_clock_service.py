"""Threat clock service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.threat_clock import ThreatClock, ThreatClockCreate, ThreatClockUpdate, CLOCK_STATUSES

def _session(slug: str):
    return Session(get_engine(slug))

def create_clock(campaign: str, data: ThreatClockCreate) -> ThreatClock:
    if data.max_value < 1: raise ValueError("max_value must be > 0")
    if data.current_value < 0: raise ValueError("current_value cannot be < 0")
    if data.current_value > data.max_value: raise ValueError("current_value cannot exceed max_value")
    with _session(campaign) as s:
        tc = ThreatClock(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(tc); s.commit(); s.refresh(tc)
        return tc

def list_clocks(campaign: str) -> list[ThreatClock]:
    with _session(campaign) as s:
        return list(s.exec(select(ThreatClock)).all())

def get_clock(campaign: str, clock_id: int) -> ThreatClock:
    with _session(campaign) as s:
        tc = s.get(ThreatClock, clock_id)
        if not tc: raise FileNotFoundError(f"Clock {clock_id} not found")
        return tc

def update_clock(campaign: str, clock_id: int, data: ThreatClockUpdate) -> ThreatClock:
    if data.status is not None and data.status not in CLOCK_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        tc = s.get(ThreatClock, clock_id)
        if not tc: raise FileNotFoundError(f"Clock {clock_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(tc, k, v)
        tc.updated_at = datetime.now(timezone.utc)
        s.add(tc); s.commit(); s.refresh(tc)
        return tc

def advance_clock(campaign: str, clock_id: int, amount: int = 1) -> ThreatClock:
    with _session(campaign) as s:
        tc = s.get(ThreatClock, clock_id)
        if not tc: raise FileNotFoundError(f"Clock {clock_id} not found")
        new_val = tc.current_value + amount
        if new_val > tc.max_value: raise ValueError(f"Cannot exceed max_value ({tc.max_value})")
        tc.current_value = new_val
        tc.updated_at = datetime.now(timezone.utc)
        s.add(tc); s.commit(); s.refresh(tc)
        return tc

def reduce_clock(campaign: str, clock_id: int, amount: int = 1) -> ThreatClock:
    with _session(campaign) as s:
        tc = s.get(ThreatClock, clock_id)
        if not tc: raise FileNotFoundError(f"Clock {clock_id} not found")
        new_val = tc.current_value - amount
        if new_val < 0: raise ValueError("current_value cannot be < 0")
        tc.current_value = new_val
        tc.updated_at = datetime.now(timezone.utc)
        s.add(tc); s.commit(); s.refresh(tc)
        return tc

def delete_clock(campaign: str, clock_id: int) -> bool:
    with _session(campaign) as s:
        tc = s.get(ThreatClock, clock_id)
        if not tc: raise FileNotFoundError(f"Clock {clock_id} not found")
        s.delete(tc); s.commit()
        return True
