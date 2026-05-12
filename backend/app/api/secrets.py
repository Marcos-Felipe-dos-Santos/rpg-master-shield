from fastapi import APIRouter, HTTPException
from app.models.secret import SecretCreate, SecretUpdate
from app.services import secret_service

router = APIRouter(prefix="/campaigns/{campaign_id}/secrets", tags=["secrets"])


@router.post("")
def create(campaign_id: str, data: SecretCreate):
    try:
        return secret_service.create_secret(campaign_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("")
def list_all(campaign_id: str):
    return secret_service.list_secrets(campaign_id)


@router.put("/{secret_id}")
def update(campaign_id: str, secret_id: int, data: SecretUpdate):
    try:
        return secret_service.update_secret(campaign_id, secret_id, data)
    except (FileNotFoundError, ValueError) as e:
        code = 404 if isinstance(e, FileNotFoundError) else 400
        raise HTTPException(code, str(e))


@router.delete("/{secret_id}")
def delete(campaign_id: str, secret_id: int):
    try:
        secret_service.delete_secret(campaign_id, secret_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Secret not found")
