from fastapi.testclient import TestClient
from app.main import app
from app.core.database import clear_engines
from pathlib import Path
import shutil

client = TestClient(app)

def setup_module(module):
    """Setup before all tests in this module."""
    clear_engines()
    for p in Path(".test_data").glob("*"):
        if p.is_dir():
            shutil.rmtree(p)

def teardown_module(module):
    """Teardown after all tests in this module."""
    clear_engines()
    for p in Path(".test_data").glob("*"):
        if p.is_dir():
            shutil.rmtree(p)

def test_phase13_search():
    # Create campaign
    res = client.post("/api/campaigns", json={"name": "P13 Search", "system": "dnd5e"})
    assert res.status_code == 200
    slug = res.json()["slug"]

    # Create Note
    client.post(f"/api/campaigns/{slug}/notes", json={"title": "Clayhost", "content": "A nice city.", "category": "location"})
    
    # Create Faction
    client.post(f"/api/campaigns/{slug}/factions", json={"name": "Black Market", "description": "Shady group", "reputation_score": -10})

    # Empty search
    res = client.get(f"/api/campaigns/{slug}/search?q=")
    assert res.status_code == 200
    assert len(res.json()) == 0

    # Short search
    res = client.get(f"/api/campaigns/{slug}/search?q=C")
    assert res.status_code == 200
    assert len(res.json()) == 0

    # Search Note
    res = client.get(f"/api/campaigns/{slug}/search?q=clay")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["title"] == "Clayhost"
    assert data[0]["type"] == "note"
    assert data[0]["target"].startswith("/notes/")

    # Search Faction
    res = client.get(f"/api/campaigns/{slug}/search?q=black")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["title"] == "Black Market"
    assert data[0]["type"] == "faction"
    assert data[0]["target"].startswith("/factions/")

def test_phase13_transform_quick_note():
    # Create campaign
    res = client.post("/api/campaigns", json={"name": "P13 Transform", "system": "dnd5e"})
    slug = res.json()["slug"]

    # Create Session
    res = client.post(f"/api/campaigns/{slug}/sessions", json={"title": "Session 1", "number": 1})
    session_id = res.json()["id"]

    # Create Quick Note
    res = client.post(f"/api/campaigns/{slug}/sessions/{session_id}/quick-notes", json={"content": "# The King\nHe is dead.", "type": "npc"})
    qn_id = res.json()["id"]

    # Transform
    res = client.post(f"/api/campaigns/{slug}/sessions/{session_id}/quick-notes/{qn_id}/transform")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "transformed"
    assert data["note"]["title"] == "The King"
    assert data["note"]["category"] == "npc"

    # Verify Quick Note is deleted
    res = client.get(f"/api/campaigns/{slug}/sessions/{session_id}/quick-notes")
    assert len(res.json()) == 0

    # Verify Event Log is generated
    res = client.get(f"/api/campaigns/{slug}/event-log?limit=10")
    events = res.json()
    assert len(events) > 0
    assert events[0]["title"] == "Quick Note transformada: The King"
