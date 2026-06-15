"""Tests for map pin endpoints — coords are normalized 0-1, no map_image field."""


def test_create_pin(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Taverna", "x": 0.5, "y": 0.75, "pin_type": "location"})
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Taverna"
    assert data["x"] == 0.5
    assert data["y"] == 0.75
    assert "map_image" not in data


def test_list_pins(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "A", "x": 0.1, "y": 0.2})
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "B", "x": 0.3, "y": 0.4})
    r = client.get(f"/api/campaigns/{campaign}/maps/pins")
    assert len(r.json()) == 2


def test_update_pin(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Old", "x": 0.0, "y": 0.0})
    r = client.put(f"/api/campaigns/{campaign}/maps/pins/1", json={"name": "New", "visible": False})
    assert r.status_code == 200
    assert r.json()["name"] == "New"
    assert r.json()["visible"] is False


def test_delete_pin(client, campaign):
    client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Gone", "x": 0.0, "y": 0.0})
    r = client.delete(f"/api/campaigns/{campaign}/maps/pins/1")
    assert r.status_code == 200


def test_pin_coords_out_of_range_rejected(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Bad", "x": 1.5, "y": 0.5})
    assert r.status_code == 422

    r = client.post(f"/api/campaigns/{campaign}/maps/pins", json={"name": "Bad", "x": 0.5, "y": -0.1})
    assert r.status_code == 422
