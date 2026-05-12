def test_create_scene(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Emboscada na floresta", "content": "Goblins atacam!"})
    assert r.status_code == 200
    assert r.json()["status"] == "prepared"


def test_update_scene_status(client, campaign):
    client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Cena 1"})
    r = client.put(f"/api/campaigns/{campaign}/scenes/1", json={"status": "used"})
    assert r.status_code == 200
    assert r.json()["status"] == "used"
    r = client.put(f"/api/campaigns/{campaign}/scenes/1", json={"status": "delayed"})
    assert r.json()["status"] == "delayed"


def test_invalid_scene_status(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Bad", "status": "invalid"})
    assert r.status_code == 400


def test_delete_scene(client, campaign):
    client.post(f"/api/campaigns/{campaign}/scenes", json={"title": "Del"})
    r = client.delete(f"/api/campaigns/{campaign}/scenes/1")
    assert r.status_code == 200
