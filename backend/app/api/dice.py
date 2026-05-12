from fastapi import APIRouter, HTTPException
from app.models.dice import DiceRollRequest
from app.services import dice_service

router = APIRouter(prefix="/campaigns/{campaign_id}/dice", tags=["dice"])


@router.post("/roll")
def roll(campaign_id: str, data: DiceRollRequest):
    try:
        return dice_service.roll_and_save(campaign_id, data.expression, data.mode)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/history")
def history(campaign_id: str, limit: int = 20):
    return dice_service.get_history(campaign_id, limit)
