from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse

from app.models.map_pin import MapPinCreate, MapPinUpdate
from app.models.campaign_map import CampaignMapCreate, CampaignMapRead
from app.services import map_pin_service
from app.services import campaign_map_service
from app.core.config import get_campaign_dir

router = APIRouter(prefix="/campaigns/{campaign_id}/maps", tags=["maps"])

_ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
_MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("/upload")
async def upload_map(campaign_id: str, file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "Filename required")

    # Reject NUL byte before any path manipulation
    if "\x00" in file.filename:
        raise HTTPException(400, "Invalid filename")

    # Sanitize: strip any directory components (handles both / and \ separators)
    safe_name = Path(file.filename.replace("\\", "/")).name
    if not safe_name:
        raise HTTPException(400, "Invalid filename")

    # Extension whitelist
    suffix = Path(safe_name).suffix.lower()
    if suffix not in _ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(_ALLOWED_EXTENSIONS))
        raise HTTPException(400, f"Extension not allowed. Allowed: {allowed}")

    # Read up to limit+1 to detect oversized files without fully buffering them
    content = await file.read(_MAX_UPLOAD_BYTES + 1)
    if len(content) > _MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File too large (max 20 MB)")

    maps_dir = get_campaign_dir(campaign_id) / "maps"
    maps_dir.mkdir(parents=True, exist_ok=True)
    (maps_dir / safe_name).write_bytes(content)
    return {"filename": safe_name, "size": len(content)}


# ── CampaignMap CRUD ─────────────────────────────────────────────────────────

@router.post("", response_model=CampaignMapRead)
def create_campaign_map(campaign_id: str, data: CampaignMapCreate):
    return campaign_map_service.create_map(campaign_id, data)


@router.get("", response_model=list[CampaignMapRead])
def list_campaign_maps(campaign_id: str):
    return campaign_map_service.list_maps(campaign_id)


@router.get("/active", response_model=CampaignMapRead | None)
def get_active_map(campaign_id: str):
    return campaign_map_service.get_active_map(campaign_id)


@router.post("/{map_id}/activate", response_model=CampaignMapRead)
def activate_campaign_map(campaign_id: str, map_id: int):
    return campaign_map_service.activate_map(campaign_id, map_id)


@router.delete("/{map_id}")
def delete_campaign_map(campaign_id: str, map_id: int):
    campaign_map_service.delete_map(campaign_id, map_id)
    return {"ok": True}


# ── Pin routes ────────────────────────────────────────────────────────────────

@router.post("/pins")
def create_pin(campaign_id: str, data: MapPinCreate):
    return map_pin_service.create_pin(campaign_id, data)


@router.get("/pins")
def list_pins(campaign_id: str, visible_only: bool = False, map_id: int | None = None):
    return map_pin_service.list_pins(campaign_id, visible_only, map_id)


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


# ── Map image file serving — MUST be last ────────────────────────────────────

@router.get("/files/{filename}")
def get_map_file(campaign_id: str, filename: str):
    maps_dir = get_campaign_dir(campaign_id) / "maps"

    # Layer 1: reject NUL byte and directory separators
    if "\x00" in filename or Path(filename).name != filename:
        raise HTTPException(400, "Invalid filename")

    # Layer 2: resolved path must remain inside maps_dir
    resolved = (maps_dir / filename).resolve()
    if not resolved.is_relative_to(maps_dir.resolve()):
        raise HTTPException(400, "Invalid filename")

    if not resolved.exists():
        raise HTTPException(404, "Map not found")
    return FileResponse(resolved)
