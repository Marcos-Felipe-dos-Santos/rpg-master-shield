"""Faction and reputation service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.faction import (Faction, FactionReputation, FactionCreate, FactionUpdate,
                                 ReputationUpdate, FACTION_STATUSES, REP_LABELS)

def _session(slug: str):
    return Session(get_engine(slug))

def create_faction(campaign: str, data: FactionCreate) -> Faction:
    if data.status not in FACTION_STATUSES: raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        f = Faction(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(f); s.commit(); s.refresh(f)
        # Auto-create reputation entry
        rep = FactionReputation(faction_id=f.id, value=0, label="neutral", updated_at=datetime.now(timezone.utc))
        s.add(rep); s.commit()
        s.refresh(f)
        return f

def list_factions(campaign: str) -> list[Faction]:
    with _session(campaign) as s:
        return list(s.exec(select(Faction)).all())

def update_faction(campaign: str, faction_id: int, data: FactionUpdate) -> Faction:
    if data.status is not None and data.status not in FACTION_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        f = s.get(Faction, faction_id)
        if not f: raise FileNotFoundError(f"Faction {faction_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(f, k, v)
        f.updated_at = datetime.now(timezone.utc)
        s.add(f); s.commit(); s.refresh(f)
        return f

def delete_faction(campaign: str, faction_id: int) -> bool:
    with _session(campaign) as s:
        f = s.get(Faction, faction_id)
        if not f: raise FileNotFoundError(f"Faction {faction_id} not found")
        # Delete reputation too
        reps = s.exec(select(FactionReputation).where(FactionReputation.faction_id == faction_id)).all()
        for r in reps: s.delete(r)
        s.delete(f); s.commit()
        return True

def list_reputations(campaign: str) -> list[dict]:
    with _session(campaign) as s:
        factions = s.exec(select(Faction)).all()
        results = []
        for f in factions:
            rep = s.exec(select(FactionReputation).where(FactionReputation.faction_id == f.id)).first()
            results.append({"faction_id": f.id, "faction_name": f.name, "faction_status": f.status,
                           "value": rep.value if rep else 0, "label": rep.label if rep else "neutral",
                           "notes": rep.notes if rep else ""})
        return results

def update_reputation(campaign: str, faction_id: int, data: ReputationUpdate) -> dict:
    if data.value < -5 or data.value > 5:
        raise ValueError("Reputation value must be between -5 and +5")
    with _session(campaign) as s:
        f = s.get(Faction, faction_id)
        if not f: raise FileNotFoundError(f"Faction {faction_id} not found")
        rep = s.exec(select(FactionReputation).where(FactionReputation.faction_id == faction_id)).first()
        if not rep:
            rep = FactionReputation(faction_id=faction_id)
            s.add(rep)
        rep.value = data.value
        rep.label = REP_LABELS.get(data.value, "neutral")
        rep.notes = data.notes
        rep.updated_at = datetime.now(timezone.utc)
        s.add(rep); s.commit(); s.refresh(rep)
        return {"faction_id": f.id, "faction_name": f.name, "value": rep.value, "label": rep.label, "notes": rep.notes}
