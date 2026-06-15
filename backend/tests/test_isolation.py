"""Task 2 — Campaign isolation: no entity from campaign A should leak to campaign B."""


def test_notes_isolation(client, campaign, campaign_b):
    """Notes created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Only in A", "content": "private"})
    r_a = client.get(f"/api/campaigns/{campaign}/notes")
    r_b = client.get(f"/api/campaigns/{campaign_b}/notes")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_pins_isolation(client, campaign, campaign_b):
    """Pins created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Pin A", "x": 0.1, "y": 0.2})
    r_a = client.get(f"/api/campaigns/{campaign}/maps/pins")
    r_b = client.get(f"/api/campaigns/{campaign_b}/maps/pins")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_secrets_isolation(client, campaign, campaign_b):
    """Secrets created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "Secret A", "content": "only here"})
    r_a = client.get(f"/api/campaigns/{campaign}/secrets")
    r_b = client.get(f"/api/campaigns/{campaign_b}/secrets")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_scenes_isolation(client, campaign, campaign_b):
    """Scenes created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Scene A", "content": "only here"})
    r_a = client.get(f"/api/campaigns/{campaign}/scenes")
    r_b = client.get(f"/api/campaigns/{campaign_b}/scenes")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_tables_isolation(client, campaign, campaign_b):
    """Tables created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/tables", json={
        "name": "Table A", "entries": [{"min_val": 1, "max_val": 1, "text": "Item", "weight": 1}]
    })
    r_a = client.get(f"/api/campaigns/{campaign}/tables")
    r_b = client.get(f"/api/campaigns/{campaign_b}/tables")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_dice_history_isolation(client, campaign, campaign_b):
    """Dice rolls in campaign A must not appear in campaign B history."""
    client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "d20"})
    r_a = client.get(f"/api/campaigns/{campaign}/dice/history")
    r_b = client.get(f"/api/campaigns/{campaign_b}/dice/history")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0


def test_sessions_isolation(client, campaign, campaign_b):
    """Sessions created in campaign A must not appear in campaign B."""
    client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "Session A", "number": 1})
    r_a = client.get(f"/api/campaigns/{campaign}/sessions")
    r_b = client.get(f"/api/campaigns/{campaign_b}/sessions")
    assert len(r_a.json()) == 1
    assert len(r_b.json()) == 0
