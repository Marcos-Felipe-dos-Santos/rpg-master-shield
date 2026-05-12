from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from app.models.map_pin import MapPinCreate, MapPinUpdate
from app.services import map_pin_service
from app.core.config import get_campaign_dir

router = APIRouter(prefix="/campaigns/{campaign_id}/maps", tags=["maps"])


@router.post("/upload")
async def upload_map(campaign_id: str, file: UploadFile = File(...)):
    maps_dir = get_campaign_dir(campaign_id) / "maps"
    maps_dir.mkdir(parents=True, exist_ok=True)
    path = maps_dir / file.filename
    content = await file.read()
    path.write_bytes(content)
    return {"filename": file.filename, "size": len(content)}


@router.get("")
def list_maps(campaign_id: str):
    maps_dir = get_campaign_dir(campaign_id) / "maps"
    if not maps_dir.exists():
        return []
    return [{"filename": f.name, "size": f.stat().st_size} for f in maps_dir.iterdir() if f.is_file()]


# Pin routes BEFORE the catch-all /{filename} route
@router.post("/pins")
def create_pin(campaign_id: str, data: MapPinCreate):
    return map_pin_service.create_pin(campaign_id, data)


@router.get("/pins")
def list_pins(campaign_id: str, visible_only: bool = False):
    return map_pin_service.list_pins(campaign_id, visible_only)


@router.put("/pins/{pin_id}")
def update_pin(campaign_id: str, pin_id: int, data: MapPinUpdate):
    try:
        return map_pin_service.update_pin(campaign_id, pin_id, data)
    except FileNotFoundError:
        raise HTTPException(404, "Pin not found")


@router.delete("/pins/{pin_id}")
def delete_pin(campaign_id: str, pin_id: int):
    try:
        map_pin_service.delete_pin(campaign_id, pin_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Pin not found")


# Catch-all for map image files — MUST be last
@router.get("/{filename}")
def get_map(campaign_id: str, filename: str):
    path = get_campaign_dir(campaign_id) / "maps" / filename
    if not path.exists():
        raise HTTPException(404, "Map not found")
    return FileResponse(path)
