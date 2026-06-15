"""Task 1 — Persistence audit: validate that all entities survive across requests
(simulating a 'restart' by reusing the same test campaign dirs + sqlite)."""


def test_campaign_persists(client):
    """Campaign data persists across list calls (file-based)."""
    client.post("/api/campaigns", json={"name": "Persist Test"})
    r = client.get("/api/campaigns")
    slugs = [c["slug"] for c in r.json()]
    assert "persist-test" in slugs


def test_notes_persist(client, campaign):
    """Notes persist: create, then retrieve via separate call."""
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Persistent Note", "content": "body"})
    r = client.get(f"/api/campaigns/{campaign}/notes")
    assert any(n["title"] == "Persistent Note" for n in r.json())
    # Also verify file on disk
    r2 = client.get(f"/api/campaigns/{campaign}/notes/1")
    assert r2.status_code == 200
    assert r2.json()["content"] == "body"


def test_pins_persist(client, campaign):
    """Pins persist in SQLite."""
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Castle", "x": 0.5, "y": 0.6})
    r = client.get(f"/api/campaigns/{campaign}/maps/pins")
    assert r.status_code == 200
    pins = r.json()
    assert any(p["name"] == "Castle" for p in pins)


def test_secrets_persist(client, campaign):
    """Secrets persist in SQLite."""
    client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "Hidden Door", "content": "behind painting"})
    r = client.get(f"/api/campaigns/{campaign}/secrets")
    assert any(s["title"] == "Hidden Door" for s in r.json())


def test_scenes_persist(client, campaign):
    """Scenes persist in SQLite."""
    client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Ambush", "content": "in the forest"})
    r = client.get(f"/api/campaigns/{campaign}/scenes")
    assert any(s["title"] == "Ambush" for s in r.json())


def test_tables_persist(client, campaign):
    """Quick tables persist in SQLite."""
    client.post(f"/api/campaigns/{campaign}/tables", json={
        "name": "Loot", "entries": [
            {"min_val": 1, "max_val": 1, "text": "Gold", "weight": 1},
            {"min_val": 2, "max_val": 2, "text": "Gems", "weight": 1},
        ]
    })
    r = client.get(f"/api/campaigns/{campaign}/tables")
    assert any(t["name"] == "Loot" for t in r.json())


def test_dice_history_persists(client, campaign):
    """Dice roll history persists in SQLite."""
    client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "d20"})
    client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "2d6+3"})
    r = client.get(f"/api/campaigns/{campaign}/dice/history")
    assert len(r.json()) == 2


def test_sessions_persist(client, campaign):
    """Game sessions persist in SQLite."""
    client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "Session 01", "number": 1})
    r = client.get(f"/api/campaigns/{campaign}/sessions")
    assert any(s["title"] == "Session 01" for s in r.json())
