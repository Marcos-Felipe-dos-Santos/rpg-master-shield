"""Search service for global text search across entities."""
from sqlmodel import Session, select, or_
from app.core.database import get_engine
from app.models.note import NoteIndex
from app.models.faction import Faction
from app.models.secret import Secret
from app.models.scene import Scene
from app.models.threat_clock import ThreatClock
from app.models.table import QuickTable

def _session(slug: str):
    return Session(get_engine(slug))

def search_campaign(campaign: str, query: str) -> list[dict]:
    if not query or len(query.strip()) < 2:
        return []
        
    q = f"%{query.strip()}%"
    results = []
    
    with _session(campaign) as s:
        # Search Notes
        notes = s.exec(select(NoteIndex).where(
            or_(NoteIndex.title.ilike(q), NoteIndex.category.ilike(q))
        )).all()
        for n in notes:
            results.append({
                "type": "note",
                "id": str(n.id),
                "title": n.title,
                "subtitle": n.category,
                "target": f"/notes/{n.id}"
            })
            
        # Search Factions
        factions = s.exec(select(Faction).where(
            or_(Faction.name.ilike(q), Faction.description.ilike(q))
        )).all()
        for f in factions:
            results.append({
                "type": "faction",
                "id": str(f.id),
                "title": f.name,
                "subtitle": "faction",
                "target": f"/factions/{f.id}"
            })
            
        # Search Secrets
        secrets = s.exec(select(Secret).where(
            or_(Secret.title.ilike(q), Secret.content.ilike(q))
        )).all()
        for sec in secrets:
            results.append({
                "type": "secret",
                "id": str(sec.id),
                "title": sec.title,
                "subtitle": "secret",
                "target": f"/secrets/{sec.id}"
            })
            
        # Search Scenes
        scenes = s.exec(select(Scene).where(
            or_(Scene.title.ilike(q), Scene.content.ilike(q))
        )).all()
        for sc in scenes:
            results.append({
                "type": "scene",
                "id": str(sc.id),
                "title": sc.title,
                "subtitle": sc.status,
                "target": f"/scenes/{sc.id}"
            })
            
        # Search Threat Clocks
        clocks = s.exec(select(ThreatClock).where(
            or_(ThreatClock.title.ilike(q), ThreatClock.description.ilike(q))
        )).all()
        for clk in clocks:
            results.append({
                "type": "threat_clock",
                "id": str(clk.id),
                "title": clk.title,
                "subtitle": f"{clk.current_value}/{clk.max_value}",
                "target": f"/threat-clocks/{clk.id}"
            })
            
        # Search Tables
        tables = s.exec(select(QuickTable).where(
            or_(QuickTable.name.ilike(q), QuickTable.description.ilike(q))
        )).all()
        for t in tables:
            results.append({
                "type": "table",
                "id": str(t.id),
                "title": t.name,
                "subtitle": "table",
                "target": f"/tables/{t.id}"
            })
            
    return results
