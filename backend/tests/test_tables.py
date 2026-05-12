def test_create_table(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/tables", json={
        "name": "Encontros Aleatórios",
        "entries": [
            {"min_val": 1, "max_val": 1, "text": "Um guarda faz uma pergunta suspeita."},
            {"min_val": 2, "max_val": 2, "text": "Um mercador oferece informação."},
        ]
    })
    assert r.status_code == 200
    assert r.json()["name"] == "Encontros Aleatórios"
    assert len(r.json()["entries"]) == 2


def test_list_tables(client, campaign):
    client.post(f"/api/campaigns/{campaign}/tables", json={"name": "T1", "entries": [{"text": "a"}]})
    client.post(f"/api/campaigns/{campaign}/tables", json={"name": "T2", "entries": [{"text": "b"}]})
    r = client.get(f"/api/campaigns/{campaign}/tables")
    assert len(r.json()) == 2


def test_roll_table(client, campaign):
    client.post(f"/api/campaigns/{campaign}/tables", json={
        "name": "Loot",
        "entries": [
            {"text": "Espada"},
            {"text": "Escudo"},
            {"text": "Poção"},
        ]
    })
    r = client.post(f"/api/campaigns/{campaign}/tables/1/roll")
    assert r.status_code == 200
    assert r.json()["result"]["text"] in ["Espada", "Escudo", "Poção"]


def test_delete_table(client, campaign):
    client.post(f"/api/campaigns/{campaign}/tables", json={"name": "Del", "entries": [{"text": "x"}]})
    r = client.delete(f"/api/campaigns/{campaign}/tables/1")
    assert r.status_code == 200
