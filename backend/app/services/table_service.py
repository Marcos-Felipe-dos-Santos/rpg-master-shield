"""Quick table service."""
import random
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.table import QuickTable, QuickTableEntry, TableCreate


def _session(slug: str):
    return Session(get_engine(slug))


def create_table(campaign: str, data: TableCreate) -> dict:
    with _session(campaign) as s:
        qt = QuickTable(name=data.name, description=data.description, dice_expression=data.dice_expression, created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(qt)
        s.commit()
        s.refresh(qt)
        entries = []
        for e in data.entries:
            entry = QuickTableEntry(table_id=qt.id, min_val=e.get("min_val", e.get("min", 1)), max_val=e.get("max_val", e.get("max", 1)), text=e.get("text", ""), weight=e.get("weight", 1))
            s.add(entry)
            entries.append(entry)
        s.commit()
        for entry in entries:
            s.refresh(entry)
        return _to_dict(qt, entries)


def list_tables(campaign: str) -> list[dict]:
    with _session(campaign) as s:
        tables = s.exec(select(QuickTable)).all()
        results = []
        for qt in tables:
            entries = s.exec(select(QuickTableEntry).where(QuickTableEntry.table_id == qt.id)).all()
            results.append(_to_dict(qt, entries))
        return results


def get_table(campaign: str, table_id: int) -> dict:
    with _session(campaign) as s:
        qt = s.get(QuickTable, table_id)
        if not qt:
            raise FileNotFoundError(f"Table {table_id} not found")
        entries = s.exec(select(QuickTableEntry).where(QuickTableEntry.table_id == qt.id)).all()
        return _to_dict(qt, entries)


def roll_table(campaign: str, table_id: int) -> dict:
    with _session(campaign) as s:
        qt = s.get(QuickTable, table_id)
        if not qt:
            raise FileNotFoundError(f"Table {table_id} not found")
        entries = list(s.exec(select(QuickTableEntry).where(QuickTableEntry.table_id == qt.id)).all())
        if not entries:
            raise ValueError("Table has no entries")
        weights = [e.weight for e in entries]
        chosen = random.choices(entries, weights=weights, k=1)[0]
        return {"table_id": qt.id, "table_name": qt.name, "result": {"id": chosen.id, "text": chosen.text, "min_val": chosen.min_val, "max_val": chosen.max_val}}


def delete_table(campaign: str, table_id: int) -> bool:
    with _session(campaign) as s:
        qt = s.get(QuickTable, table_id)
        if not qt:
            raise FileNotFoundError(f"Table {table_id} not found")
        entries = s.exec(select(QuickTableEntry).where(QuickTableEntry.table_id == qt.id)).all()
        for e in entries:
            s.delete(e)
        s.delete(qt)
        s.commit()
        return True


def _to_dict(qt: QuickTable, entries: list) -> dict:
    return {
        "id": qt.id,
        "name": qt.name,
        "description": qt.description,
        "dice_expression": qt.dice_expression,
        "entries": [{"id": e.id, "min_val": e.min_val, "max_val": e.max_val, "text": e.text, "weight": e.weight} for e in entries],
        "created_at": qt.created_at.isoformat() if qt.created_at else "",
        "updated_at": qt.updated_at.isoformat() if qt.updated_at else "",
    }
