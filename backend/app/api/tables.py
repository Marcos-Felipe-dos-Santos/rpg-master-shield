from fastapi import APIRouter, HTTPException
from app.models.table import TableCreate
from app.services import table_service

router = APIRouter(prefix="/campaigns/{campaign_id}/tables", tags=["tables"])


@router.post("")
def create(campaign_id: str, data: TableCreate):
    return table_service.create_table(campaign_id, data)


@router.get("")
def list_all(campaign_id: str):
    return table_service.list_tables(campaign_id)


@router.get("/{table_id}")
def get(campaign_id: str, table_id: int):
    try:
        return table_service.get_table(campaign_id, table_id)
    except FileNotFoundError:
        raise HTTPException(404, "Table not found")


@router.post("/{table_id}/roll")
def roll(campaign_id: str, table_id: int):
    try:
        return table_service.roll_table(campaign_id, table_id)
    except (FileNotFoundError, ValueError) as e:
        code = 404 if isinstance(e, FileNotFoundError) else 400
        raise HTTPException(code, str(e))


@router.delete("/{table_id}")
def delete(campaign_id: str, table_id: int):
    try:
        table_service.delete_table(campaign_id, table_id)
        return {"ok": True}
    except FileNotFoundError:
        raise HTTPException(404, "Table not found")
