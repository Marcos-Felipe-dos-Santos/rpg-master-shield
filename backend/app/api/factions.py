from fastapi import APIRouter, HTTPException
from app.models.faction import FactionCreate, FactionUpdate, ReputationUpdate
from app.services import faction_service

router = APIRouter(prefix="/campaigns/{campaign_id}/factions", tags=["factions"])

@router.post("")
def create(campaign_id: str, data: FactionCreate):
    try:
        return faction_service.create_faction(campaign_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get("")
def list_all(campaign_id: str):
    return faction_service.list_factions(campaign_id)

@router.put("/{faction_id}")
def update(campaign_id: str, faction_id: int, data: FactionUpdate):
    try:
        return faction_service.update_faction(campaign_id, faction_id, data)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))

@router.delete("/{faction_id}")
def delete(campaign_id: str, faction_id: int):
    try:
        faction_service.delete_faction(campaign_id, faction_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Faction not found")

@router.get("/reputations")
def list_reputations(campaign_id: str):
    return faction_service.list_reputations(campaign_id)

@router.put("/{faction_id}/reputation")
def update_reputation(campaign_id: str, faction_id: int, data: ReputationUpdate):
    try:
        return faction_service.update_reputation(campaign_id, faction_id, data)
    except (FileNotFoundError, ValueError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 404, str(e))
