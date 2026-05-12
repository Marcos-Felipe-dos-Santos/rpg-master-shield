"""Session management service."""
from datetime import datetime, timezone
from sqlmodel import Session as SqlSession, select
from app.core.database import get_engine
from app.models.session import GameSession, SessionCreate, SessionUpdate

def _session(slug: str):
    return SqlSession(get_engine(slug))

def create_session(campaign: str, data: SessionCreate) -> GameSession:
    with _session(campaign) as s:
        gs = GameSession(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(gs); s.commit(); s.refresh(gs)
        return gs

def list_sessions(campaign: str) -> list[GameSession]:
    with _session(campaign) as s:
        return list(s.exec(select(GameSession).order_by(GameSession.number)).all())

def get_session_by_id(campaign: str, session_id: int) -> GameSession:
    with _session(campaign) as s:
        gs = s.get(GameSession, session_id)
        if not gs: raise FileNotFoundError(f"Session {session_id} not found")
        return gs

def update_session(campaign: str, session_id: int, data: SessionUpdate) -> GameSession:
    with _session(campaign) as s:
        gs = s.get(GameSession, session_id)
        if not gs: raise FileNotFoundError(f"Session {session_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(gs, k, v)
        gs.updated_at = datetime.now(timezone.utc)
        s.add(gs); s.commit(); s.refresh(gs)
        return gs

def get_active_session(campaign: str) -> GameSession:
    with _session(campaign) as s:
        gs = s.exec(select(GameSession).where(GameSession.status == "active")).first()
        if not gs: raise FileNotFoundError("No active session")
        return gs

def activate_session(campaign: str, session_id: int) -> GameSession:
    with _session(campaign) as s:
        # Deactivate any current active session
        active = s.exec(select(GameSession).where(GameSession.status == "active")).all()
        for a in active:
            a.status = "planned"
            a.updated_at = datetime.now(timezone.utc)
            s.add(a)
        gs = s.get(GameSession, session_id)
        if not gs: raise FileNotFoundError(f"Session {session_id} not found")
        gs.status = "active"
        gs.updated_at = datetime.now(timezone.utc)
        s.add(gs); s.commit(); s.refresh(gs)
        return gs

def complete_session(campaign: str, session_id: int) -> GameSession:
    with _session(campaign) as s:
        gs = s.get(GameSession, session_id)
        if not gs: raise FileNotFoundError(f"Session {session_id} not found")
        gs.status = "completed"
        gs.updated_at = datetime.now(timezone.utc)
        s.add(gs); s.commit(); s.refresh(gs)
        return gs
