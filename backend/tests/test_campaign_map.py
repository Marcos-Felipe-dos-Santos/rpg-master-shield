"""Tests for CampaignMap entity — CRUD, activation invariant, isolation, pin blocking."""
import pytest


# ── Helpers ──────────────────────────────────────────────────────────────────

def _create_map(client, campaign, name="Mapa A", image_path="mapa_a.png", is_active=False):
    r = client.post(f"/api/campaigns/{campaign}/maps", json={
        "name": name,
        "image_path": image_path,
        "is_active": is_active,
    })
    assert r.status_code == 200, r.text
    return r.json()


def _create_pin(client, campaign, name="Pin", x=0.5, y=0.5, map_id=None):
    payload = {"name": name, "x": x, "y": y}
    if map_id is not None:
        payload["map_id"] = map_id
    r = client.post(f"/api/campaigns/{campaign}/maps/pins", json=payload)
    assert r.status_code == 200, r.text
    return r.json()


# ── Create / List ─────────────────────────────────────────────────────────────

def test_create_campaign_map(client, campaign):
    m = _create_map(client, campaign, name="Mapa Principal", is_active=True)
    assert m["id"] is not None
    assert m["name"] == "Mapa Principal"
    assert m["is_active"] is True


def test_list_campaign_maps(client, campaign):
    _create_map(client, campaign, "Mapa 1")
    _create_map(client, campaign, "Mapa 2")
    r = client.get(f"/api/campaigns/{campaign}/maps")
    assert r.status_code == 200
    assert len(r.json()) == 2


# ── Activation invariant: only one active per campaign ───────────────────────

def test_only_one_active_map_per_campaign(client, campaign):
    m1 = _create_map(client, campaign, "M1", is_active=True)
    m2 = _create_map(client, campaign, "M2", is_active=False)

    # Activate M2 — M1 must become inactive
    r = client.post(f"/api/campaigns/{campaign}/maps/{m2['id']}/activate")
    assert r.status_code == 200
    assert r.json()["is_active"] is True

    maps = client.get(f"/api/campaigns/{campaign}/maps").json()
    active = [m for m in maps if m["is_active"]]
    assert len(active) == 1
    assert active[0]["id"] == m2["id"]


def test_activate_deactivates_previous(client, campaign):
    m1 = _create_map(client, campaign, "M1", is_active=True)
    m2 = _create_map(client, campaign, "M2", is_active=False)

    client.post(f"/api/campaigns/{campaign}/maps/{m2['id']}/activate")

    maps = {m["id"]: m for m in client.get(f"/api/campaigns/{campaign}/maps").json()}
    assert maps[m1["id"]]["is_active"] is False
    assert maps[m2["id"]]["is_active"] is True


def test_get_active_map(client, campaign):
    _create_map(client, campaign, "Inativo", is_active=False)
    m_active = _create_map(client, campaign, "Ativo", is_active=True)

    r = client.get(f"/api/campaigns/{campaign}/maps/active")
    assert r.status_code == 200
    assert r.json()["id"] == m_active["id"]


def test_get_active_map_none(client, campaign):
    _create_map(client, campaign, "Inativo", is_active=False)
    r = client.get(f"/api/campaigns/{campaign}/maps/active")
    assert r.status_code == 200
    assert r.json() is None


# ── Delete ────────────────────────────────────────────────────────────────────

def test_delete_map_without_pins(client, campaign):
    m = _create_map(client, campaign, "Deletável")
    r = client.delete(f"/api/campaigns/{campaign}/maps/{m['id']}")
    assert r.status_code == 200
    assert r.json()["ok"] is True

    maps = client.get(f"/api/campaigns/{campaign}/maps").json()
    assert not any(x["id"] == m["id"] for x in maps)


def test_delete_map_with_pins_blocked(client, campaign):
    m = _create_map(client, campaign, "Com Pins")
    _create_pin(client, campaign, name="Pin Vinculado", map_id=m["id"])

    r = client.delete(f"/api/campaigns/{campaign}/maps/{m['id']}")
    assert r.status_code == 409, f"Esperado 409, recebeu {r.status_code}"


def test_delete_nonexistent_map(client, campaign):
    r = client.delete(f"/api/campaigns/{campaign}/maps/9999")
    assert r.status_code == 404


# ── Campaign isolation ────────────────────────────────────────────────────────

def test_maps_isolated_between_campaigns(client, campaign, campaign_b):
    _create_map(client, campaign, "Mapa da Campanha A")

    maps_b = client.get(f"/api/campaigns/{campaign_b}/maps").json()
    assert len(maps_b) == 0, "Mapas de campanha A não devem aparecer em campanha B"


def test_activation_isolated_between_campaigns(client, campaign, campaign_b):
    m_a = _create_map(client, campaign, "Mapa A", is_active=True)
    m_b = _create_map(client, campaign_b, "Mapa B", is_active=True)

    # Activate another map in campaign B
    m_b2 = _create_map(client, campaign_b, "Mapa B2", is_active=False)
    client.post(f"/api/campaigns/{campaign_b}/maps/{m_b2['id']}/activate")

    # Campaign A's active map must be unchanged
    maps_a = client.get(f"/api/campaigns/{campaign}/maps").json()
    active_a = [m for m in maps_a if m["is_active"]]
    assert len(active_a) == 1
    assert active_a[0]["id"] == m_a["id"]


# ── Pins with map_id ──────────────────────────────────────────────────────────

def test_pin_with_map_id_stored(client, campaign):
    m = _create_map(client, campaign, "Mapa Pins")
    pin = _create_pin(client, campaign, name="Cidade", x=0.3, y=0.7, map_id=m["id"])
    assert pin["map_id"] == m["id"]
    assert pin["x"] == 0.3
    assert pin["y"] == 0.7


def test_list_pins_filtered_by_map_id(client, campaign):
    m1 = _create_map(client, campaign, "Mapa 1")
    m2 = _create_map(client, campaign, "Mapa 2")

    _create_pin(client, campaign, "Pin A", map_id=m1["id"])
    _create_pin(client, campaign, "Pin B", map_id=m2["id"])
    _create_pin(client, campaign, "Pin C", map_id=m2["id"])

    r = client.get(f"/api/campaigns/{campaign}/maps/pins?map_id={m2['id']}")
    assert r.status_code == 200
    pins = r.json()
    assert len(pins) == 2
    assert all(p["map_id"] == m2["id"] for p in pins)


def test_pin_coords_normalized_persisted(client, campaign):
    pin = _create_pin(client, campaign, "Extremo", x=0.0, y=1.0)
    assert pin["x"] == 0.0
    assert pin["y"] == 1.0

    pin2 = _create_pin(client, campaign, "Centro", x=0.5, y=0.5)
    assert pin2["x"] == 0.5
    assert pin2["y"] == 0.5


# ── seed_demo idempotency ─────────────────────────────────────────────────────

def test_seed_demo_idempotent(client):
    """seed() chamado 2x não deve duplicar mapas ou pins."""
    from app.scripts.seed_demo import seed

    seed()
    maps_1 = client.get("/api/campaigns/marés-de-cinzas/maps").json()
    pins_1 = client.get("/api/campaigns/marés-de-cinzas/maps/pins").json()

    seed()
    maps_2 = client.get("/api/campaigns/marés-de-cinzas/maps").json()
    pins_2 = client.get("/api/campaigns/marés-de-cinzas/maps/pins").json()

    assert len(maps_2) == len(maps_1), "seed() duplicou mapas"
    assert len(pins_2) == len(pins_1), "seed() duplicou pins"


def test_seed_demo_map_is_active(client):
    """O mapa criado pelo seed deve ser o mapa ativo."""
    from app.scripts.seed_demo import seed
    seed()

    r = client.get("/api/campaigns/marés-de-cinzas/maps/active")
    assert r.status_code == 200
    active = r.json()
    assert active is not None
    assert active["name"] == "default"


def test_seed_demo_pin_coords_normalized(client):
    """Pins do seed devem ter coords em 0-1."""
    from app.scripts.seed_demo import seed
    seed()

    pins = client.get("/api/campaigns/marés-de-cinzas/maps/pins").json()
    assert pins, "Nenhum pin criado pelo seed"
    for pin in pins:
        assert 0.0 <= pin["x"] <= 1.0, f"x fora de [0,1]: {pin['x']}"
        assert 0.0 <= pin["y"] <= 1.0, f"y fora de [0,1]: {pin['y']}"
