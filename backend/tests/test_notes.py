def test_create_note(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Gandalf", "content": "Um mago poderoso", "tags": ["npc"]})
    assert r.status_code == 200
    data = r.json()
    assert data["title"] == "Gandalf"
    assert data["slug"] == "gandalf"


def test_list_notes(client, campaign):
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Note A", "content": "aaa"})
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Note B", "content": "bbb"})
    r = client.get(f"/api/campaigns/{campaign}/notes")
    assert len(r.json()) == 2


def test_get_note_with_frontmatter(client, campaign):
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Frodo", "content": "Um hobbit", "tags": ["npc", "protagonist"], "category": "npcs"})
    r = client.get(f"/api/campaigns/{campaign}/notes/1")
    data = r.json()
    assert data["title"] == "Frodo"
    assert "npc" in data["tags"]
    assert data["category"] == "npcs"


def test_detect_wiki_links(client, campaign):
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Rivendell", "content": "Casa de [[Elrond]] e local de [[O Conselho]]."})
    r = client.get(f"/api/campaigns/{campaign}/notes/1")
    links = r.json()["links"]
    assert "Elrond" in links
    assert "O Conselho" in links


def test_backlinks(client, campaign):
    # Create target note
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Elrond", "content": "Senhor de Rivendell"})
    # Create note that links to Elrond
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Rivendell", "content": "Casa de [[Elrond]]"})
    r = client.get(f"/api/campaigns/{campaign}/notes/1/backlinks")
    assert r.status_code == 200
    backlinks = r.json()
    assert any(b["title"] == "Rivendell" for b in backlinks)


def test_update_note(client, campaign):
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Edit Me", "content": "v1"})
    r = client.put(f"/api/campaigns/{campaign}/notes/1", json={"content": "v2 updated"})
    assert r.status_code == 200
    assert r.json()["content"] == "v2 updated"


def test_delete_note(client, campaign):
    client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Delete Me", "content": "bye"})
    r = client.delete(f"/api/campaigns/{campaign}/notes/1")
    assert r.status_code == 200
    r2 = client.get(f"/api/campaigns/{campaign}/notes/1")
    assert r2.status_code == 404
