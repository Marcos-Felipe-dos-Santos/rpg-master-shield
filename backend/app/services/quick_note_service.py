"""Quick note service — session-scoped quick notes."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.quick_note import QuickNote, QuickNoteCreate, QuickNoteUpdate, QUICK_NOTE_TYPES

def _session(slug: str):
    return Session(get_engine(slug))

def create_quick_note(campaign: str, session_id: int, data: QuickNoteCreate) -> QuickNote:
    if data.type not in QUICK_NOTE_TYPES:
        raise ValueError(f"Invalid type: {data.type}")
    with _session(campaign) as s:
        qn = QuickNote(session_id=session_id, content=data.content, type=data.type,
                       created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(qn); s.commit(); s.refresh(qn)
        return qn

def list_quick_notes(campaign: str, session_id: int, note_type: str | None = None) -> list[QuickNote]:
    with _session(campaign) as s:
        q = select(QuickNote).where(QuickNote.session_id == session_id)
        if note_type:
            q = q.where(QuickNote.type == note_type)
        return list(s.exec(q.order_by(QuickNote.created_at)).all())

def update_quick_note(campaign: str, note_id: int, data: QuickNoteUpdate) -> QuickNote:
    with _session(campaign) as s:
        qn = s.get(QuickNote, note_id)
        if not qn: raise FileNotFoundError(f"QuickNote {note_id} not found")
        if data.type is not None and data.type not in QUICK_NOTE_TYPES:
            raise ValueError(f"Invalid type: {data.type}")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(qn, k, v)
        qn.updated_at = datetime.now(timezone.utc)
        s.add(qn); s.commit(); s.refresh(qn)
        return qn

from app.services import note_service, event_log_service

def delete_quick_note(campaign: str, note_id: int) -> bool:
    with _session(campaign) as s:
        qn = s.get(QuickNote, note_id)
        if not qn: raise FileNotFoundError(f"QuickNote {note_id} not found")
        s.delete(qn); s.commit()
        return True

def transform_to_note(campaign: str, session_id: int, note_id: int) -> dict:
    with _session(campaign) as s:
        qn = s.get(QuickNote, note_id)
        if not qn: raise FileNotFoundError(f"QuickNote {note_id} not found")
        
        # Generate note
        title = f"Nota Rápida {qn.id}"
        if len(qn.content) > 10:
            first_line = qn.content.split('\n')[0][:30].strip()
            title = first_line.replace("#", "").strip()
            
        content = qn.content
        category = qn.type if qn.type in ["note", "npc", "location", "event", "consequence"] else "note"
        
        # Create markdown note
        new_note = note_service.create_note(campaign, title=title, content=content, category=category, tags=["quick_note"])
        
        # Log event
        event_log_service.log_auto(campaign, f"Quick Note transformada: {title}", f"Transformou Quick Note {note_id} em Nota {new_note.id}", "manual", session_id)
        
        # Delete quick note
        s.delete(qn); s.commit()
        
        return {"note": new_note, "status": "transformed"}
