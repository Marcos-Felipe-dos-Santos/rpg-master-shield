"""Event log service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.event_log import EventLog, EventLogCreate, EVENT_TYPES

def _session(slug: str):
    return Session(get_engine(slug))

def create_event(campaign: str, data: EventLogCreate) -> EventLog:
    if data.event_type not in EVENT_TYPES:
        raise ValueError(f"Invalid event_type: {data.event_type}")
    with _session(campaign) as s:
        ev = EventLog(session_id=data.session_id, title=data.title, description=data.description,
                      event_type=data.event_type, created_at=datetime.now(timezone.utc))
        s.add(ev); s.commit(); s.refresh(ev)
        return ev

def list_events(campaign: str, session_id: int | None = None, limit: int = 50) -> list[EventLog]:
    with _session(campaign) as s:
        q = select(EventLog)
        if session_id is not None:
            q = q.where(EventLog.session_id == session_id)
        return list(s.exec(q.order_by(EventLog.id.desc()).limit(limit)).all())

def log_auto(campaign: str, title: str, description: str = "", event_type: str = "manual", session_id: int | None = None) -> EventLog:
    """Convenience for auto-logging from other services."""
    return create_event(campaign, EventLogCreate(session_id=session_id, title=title, description=description, event_type=event_type))
