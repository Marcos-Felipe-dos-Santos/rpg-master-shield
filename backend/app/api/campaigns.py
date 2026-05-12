from fastapi import APIRouter, HTTPException, Query
from app.models.campaign import CampaignCreate, CampaignUpdate
from app.services import campaign_service, search_service

router = APIRouter(prefix="/campaigns", tags=["campaigns"])

@router.get("/{campaign_id}/search")
def search(campaign_id: str, q: str = Query("")):
    try:
        return search_service.search_campaign(campaign_id, q)
    except FileNotFoundError:
        raise HTTPException(404, "Campaign not found")


@router.post("")
def create(data: CampaignCreate):
    try:
        return campaign_service.create_campaign(data.name, data.description, data.system)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("")
def list_all():
    return campaign_service.list_campaigns()


@router.get("/{campaign_id}")
def get(campaign_id: str):
    try:
        return campaign_service.get_campaign(campaign_id)
    except FileNotFoundError:
        raise HTTPException(404, "Campaign not found")


@router.put("/{campaign_id}")
def update(campaign_id: str, data: CampaignUpdate):
    try:
        return campaign_service.update_campaign(campaign_id, data.name, data.description, data.system)
    except FileNotFoundError:
        raise HTTPException(404, "Campaign not found")


@router.delete("/{campaign_id}")
def delete(campaign_id: str):
    try:
        campaign_service.delete_campaign(campaign_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Campaign not found")
