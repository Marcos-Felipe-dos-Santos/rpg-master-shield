from fastapi import APIRouter, HTTPException
from app.models.session import SessionCreate, SessionUpdate
from app.services import session_service
from app.models.quick_note import QuickNoteCreate, QuickNoteUpdate
from app.services import quick_note_service

router = APIRouter(prefix="/campaigns/{campaign_id}/sessions", tags=["sessions"])

@router.post("")
def create(campaign_id: str, data: SessionCreate):
    return session_service.create_session(campaign_id, data)

@router.get("")
def list_all(campaign_id: str):
    return session_service.list_sessions(campaign_id)

@router.get("/active")
def get_active(campaign_id: str):
    try:
        return session_service.get_active_session(campaign_id)
    except FileNotFoundError:
        raise HTTPException(404, "No active session")

@router.get("/{session_id}")
def get(campaign_id: str, session_id: int):
    try:
        return session_service.get_session_by_id(campaign_id, session_id)
    except FileNotFoundError:
        raise HTTPException(404, "Session not found")

@router.put("/{session_id}")
def update(campaign_id: str, session_id: int, data: SessionUpdate):
    try:
        return session_service.update_session(campaign_id, session_id, data)
    except FileNotFoundError:
        raise HTTPException(404, "Session not found")

@router.post("/{session_id}/activate")
def activate(campaign_id: str, session_id: int):
    try:
        return session_service.activate_session(campaign_id, session_id)
    except FileNotFoundError:
        raise HTTPException(404, "Session not found")

@router.post("/{session_id}/complete")
def complete(campaign_id: str, session_id: int):
    try:
        return session_service.complete_session(campaign_id, session_id)
    except FileNotFoundError:
        raise HTTPException(404, "Session not found")

# --- Quick notes sub-routes ---
@router.post("/{session_id}/quick-notes")
def create_quick_note(campaign_id: str, session_id: int, data: QuickNoteCreate):
    try:
        return quick_note_service.create_quick_note(campaign_id, session_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get("/{session_id}/quick-notes")
def list_quick_notes(campaign_id: str, session_id: int, type: str | None = None):
    return quick_note_service.list_quick_notes(campaign_id, session_id, type)

@router.put("/{session_id}/quick-notes/{note_id}")
def update_quick_note(campaign_id: str, session_id: int, note_id: int, data: QuickNoteUpdate):
    try:
        return quick_note_service.update_quick_note(campaign_id, note_id, data)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))

@router.delete("/{session_id}/quick-notes/{note_id}")
def delete_quick_note(campaign_id: str, session_id: int, note_id: int):
    try:
        quick_note_service.delete_quick_note(campaign_id, note_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Quick note not found")

@router.post("/{session_id}/quick-notes/{note_id}/transform")
def transform_quick_note(campaign_id: str, session_id: int, note_id: int):
    try:
        return quick_note_service.transform_to_note(campaign_id, session_id, note_id)
    except FileNotFoundError:
        raise HTTPException(404, "Quick note not found")
