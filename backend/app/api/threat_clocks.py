from fastapi import APIRouter, HTTPException
from app.models.threat_clock import ThreatClockCreate, ThreatClockUpdate
from app.services import threat_clock_service

router = APIRouter(prefix="/campaigns/{campaign_id}/threat-clocks", tags=["threat-clocks"])

@router.post("")
def create(campaign_id: str, data: ThreatClockCreate):
    try:
        return threat_clock_service.create_clock(campaign_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get("")
def list_all(campaign_id: str):
    return threat_clock_service.list_clocks(campaign_id)

@router.put("/{clock_id}")
def update(campaign_id: str, clock_id: int, data: ThreatClockUpdate):
    try:
        return threat_clock_service.update_clock(campaign_id, clock_id, data)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))

@router.post("/{clock_id}/advance")
def advance(campaign_id: str, clock_id: int, amount: int = 1):
    try:
        return threat_clock_service.advance_clock(campaign_id, clock_id, amount)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))

@router.post("/{clock_id}/reduce")
def reduce(campaign_id: str, clock_id: int, amount: int = 1):
    try:
        return threat_clock_service.reduce_clock(campaign_id, clock_id, amount)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))

@router.delete("/{clock_id}")
def delete(campaign_id: str, clock_id: int):
    try:
        threat_clock_service.delete_clock(campaign_id, clock_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Clock not found")
