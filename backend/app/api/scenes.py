from fastapi import APIRouter, HTTPException
from app.models.scene import SceneCreate, SceneUpdate
from app.services import scene_service

router = APIRouter(prefix="/campaigns/{campaign_id}/scenes", tags=["scenes"])


@router.post("")
def create(campaign_id: str, data: SceneCreate):
    try:
        return scene_service.create_scene(campaign_id, data)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("")
def list_all(campaign_id: str):
    return scene_service.list_scenes(campaign_id)


@router.put("/{scene_id}")
def update(campaign_id: str, scene_id: int, data: SceneUpdate):
    try:
        return scene_service.update_scene(campaign_id, scene_id, data)
    except (FileNotFoundError, ValueError) as e:
        code = 404 if isinstance(e, FileNotFoundError) else 400
        raise HTTPException(code, str(e))


@router.delete("/{scene_id}")
def delete(campaign_id: str, scene_id: int):
    try:
        scene_service.delete_scene(campaign_id, scene_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Scene not found")
