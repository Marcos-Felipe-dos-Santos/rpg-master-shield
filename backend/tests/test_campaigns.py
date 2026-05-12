from app.core.config import get_campaign_dir


def test_create_campaign(client):
    r = client.post("/api/campaigns", json={"name": "Minha Campanha", "description": "Aventura épica"})
    assert r.status_code == 200
    data = r.json()
    assert data["slug"] == "minha-campanha"
    assert data["name"] == "Minha Campanha"


def test_list_campaigns(client):
    client.post("/api/campaigns", json={"name": "Camp A"})
    client.post("/api/campaigns", json={"name": "Camp B"})
    r = client.get("/api/campaigns")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_get_campaign(client):
    client.post("/api/campaigns", json={"name": "Get Test"})
    r = client.get("/api/campaigns/get-test")
    assert r.status_code == 200
    assert r.json()["name"] == "Get Test"


def test_campaign_creates_directory_structure(client):
    client.post("/api/campaigns", json={"name": "Dir Test"})
    d = get_campaign_dir("dir-test")
    assert d.exists()
    assert (d / "campaign.yml").exists()
    assert (d / "campaign.sqlite").exists()
    assert (d / "notes").is_dir()
    assert (d / "notes" / "npcs").is_dir()
    assert (d / "maps").is_dir()
    assert (d / "assets").is_dir()


def test_delete_campaign(client):
    client.post("/api/campaigns", json={"name": "Delete Me"})
    r = client.delete("/api/campaigns/delete-me")
    assert r.status_code == 200
    r2 = client.get("/api/campaigns/delete-me")
    assert r2.status_code == 404
