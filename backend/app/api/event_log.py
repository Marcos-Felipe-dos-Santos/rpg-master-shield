from fastapi import APIRouter, HTTPException
from app.models.event_log import EventLogCreate
from app.services import event_log_service

router = APIRouter(prefix="/campaigns/{campaign_id}", tags=["event-log"])

@router.post("/event-log")
def create_event(campaign_id: str, data: EventLogCreate):
    try:
        return event_log_service.create_event(campaign_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get("/event-log")
def list_events(campaign_id: str, limit: int = 50):
    return event_log_service.list_events(campaign_id, limit=limit)

@router.get("/sessions/{session_id}/event-log")
def list_session_events(campaign_id: str, session_id: int, limit: int = 50):
    return event_log_service.list_events(campaign_id, session_id=session_id, limit=limit)
