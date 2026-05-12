def test_create_secret(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "O traidor", "content": "É o mordomo"})
    assert r.status_code == 200
    assert r.json()["status"] == "hidden"


def test_update_secret_status(client, campaign):
    client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "Segredo", "content": "Algo oculto"})
    r = client.put(f"/api/campaigns/{campaign}/secrets/1", json={"status": "rumor"})
    assert r.status_code == 200
    assert r.json()["status"] == "rumor"
    r = client.put(f"/api/campaigns/{campaign}/secrets/1", json={"status": "revealed"})
    assert r.json()["status"] == "revealed"


def test_invalid_secret_status(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "Bad", "status": "invalid_status"})
    assert r.status_code == 400


def test_delete_secret(client, campaign):
    client.post(f"/api/campaigns/{campaign}/secrets", json={"title": "Del", "content": "bye"})
    r = client.delete(f"/api/campaigns/{campaign}/secrets/1")
    assert r.status_code == 200
