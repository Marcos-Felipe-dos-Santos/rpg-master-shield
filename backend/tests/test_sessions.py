def test_create_session(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "Sessão 1", "number": 1})
    assert r.status_code == 200
    assert r.json()["title"] == "Sessão 1"


def test_list_sessions(client, campaign):
    client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S2", "number": 2})
    r = client.get(f"/api/campaigns/{campaign}/sessions")
    assert len(r.json()) == 2


def test_update_session(client, campaign):
    client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    r = client.put(f"/api/campaigns/{campaign}/sessions/1", json={"status": "completed", "summary": "Epic session!"})
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
