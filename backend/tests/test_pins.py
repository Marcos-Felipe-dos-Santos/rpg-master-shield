def test_create_pin(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Taverna", "x": 100.5, "y": 200.3, "pin_type": "location"})
    assert r.status_code == 200
    assert r.json()["name"] == "Taverna"


def test_list_pins(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "A", "x": 10, "y": 20})
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "B", "x": 30, "y": 40})
    r = client.get(f"/api/campaigns/{campaign}/maps/pins")
    assert len(r.json()) == 2


def test_update_pin(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Old", "x": 0, "y": 0})
    r = client.put(f"/api/campaigns/{campaign}/maps/pins/1", json={"name": "New", "visible": False})
    assert r.status_code == 200
    assert r.json()["name"] == "New"
    assert r.json()["visible"] is False


def test_delete_pin(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Gone", "x": 0, "y": 0})
    r = client.delete(f"/api/campaigns/{campaign}/maps/pins/1")
    assert r.status_code == 200
