from fastapi import APIRouter, HTTPException
from app.models.note import NoteCreate, NoteUpdate
from app.services import note_service, backlink_service

router = APIRouter(prefix="/campaigns/{campaign_id}/notes", tags=["notes"])


@router.post("")
def create(campaign_id: str, data: NoteCreate):
    try:
        return note_service.create_note(campaign_id, data.title, data.content, data.category, data.tags)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("")
def list_all(campaign_id: str):
    return note_service.list_notes(campaign_id)


@router.get("/{note_id}")
def get(campaign_id: str, note_id: int):
    try:
        return note_service.get_note(campaign_id, note_id)
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@router.put("/{note_id}")
def update(campaign_id: str, note_id: int, data: NoteUpdate):
    try:
        return note_service.update_note(campaign_id, note_id, data.title, data.content, data.category, data.tags)
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@router.delete("/{note_id}")
def delete(campaign_id: str, note_id: int):
    try:
        note_service.delete_note(campaign_id, note_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")


@router.get("/{note_id}/backlinks")
def backlinks(campaign_id: str, note_id: int):
    try:
        return backlink_service.get_backlinks(campaign_id, note_id)
    except FileNotFoundError:
        raise HTTPException(404, "Note not found")
