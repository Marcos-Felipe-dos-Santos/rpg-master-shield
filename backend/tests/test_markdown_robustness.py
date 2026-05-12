"""Task 3 — Markdown robustness: accents, spaces, missing frontmatter, wiki-links edge cases."""


def test_note_with_spaces_in_title(client, campaign):
    """Notes with spaces in title should slugify correctly."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Porto das Águias", "content": "Um porto antigo"})
    assert r.status_code == 200
    data = r.json()
    assert data["slug"] == "porto-das-águias"  # Portuguese accents preserved in slugs
    assert data["title"] == "Porto das Águias"


def test_note_with_accents(client, campaign):
    """Notes with Portuguese accents should work correctly."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Coração da Floresta",
        "content": "Árvores mágicas, pássaros encantados, água cristalina."
    })
    assert r.status_code == 200
    data = r.json()
    assert "Coração da Floresta" == data["title"]
    # Verify content round-trips correctly
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{data['id']}")
    assert "pássaros" in r2.json()["content"]


def test_note_with_cedilla_and_tilde(client, campaign):
    """Notes with ç, ã, õ should be handled properly."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Informações do Vilão",
        "content": "Descrição do vilão com ação maléfica"
    })
    assert r.status_code == 200
    assert r.json()["title"] == "Informações do Vilão"


def test_multiple_wiki_links(client, campaign):
    """Multiple wiki-links in the same note should all be detected."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Resumo", "content": "Veja [[Gandalf]], [[Frodo]] e [[Aragorn]]."
    })
    assert r.status_code == 200
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{r.json()['id']}")
    links = r2.json()["links"]
    assert "Gandalf" in links
    assert "Frodo" in links
    assert "Aragorn" in links
    assert len(links) == 3


def test_repeated_wiki_links(client, campaign):
    """Repeated wiki-links should appear multiple times in extraction (regex findall)."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Test Repeat", "content": "[[Gandalf]] é amigo de [[Frodo]]. [[Gandalf]] também ajudou."
    })
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{r.json()['id']}")
    links = r2.json()["links"]
    assert links.count("Gandalf") == 2
    assert links.count("Frodo") == 1


def test_wiki_link_with_spaces(client, campaign):
    """Wiki-links with spaces like [[Nome da Nota]] should be detected."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Test Links", "content": "Veja [[Mercado Negro de Clayhost]] para info."
    })
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{r.json()['id']}")
    assert "Mercado Negro de Clayhost" in r2.json()["links"]


def test_backlinks_title_vs_slug(client, campaign):
    """Backlinks should match even when the link text is the title (not the slug)."""
    # Create target note
    r1 = client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Doran Velas-Negras", "content": "Um pirata"})
    target_id = r1.json()["id"]
    # Create note linking by title (not slug)
    client.post(f"/api/campaigns/{campaign}/notes", json={
        "title": "Tripulação", "content": "O capitão é [[Doran Velas-Negras]]."
    })
    # Check backlinks
    r = client.get(f"/api/campaigns/{campaign}/notes/{target_id}/backlinks")
    assert r.status_code == 200
    assert any(b["title"] == "Tripulação" for b in r.json())


def test_note_content_without_frontmatter(client, campaign):
    """Reading a note whose .md file has no YAML frontmatter should not crash."""
    from app.markdown.parser import parse_note
    # Content without frontmatter — just raw markdown
    result = parse_note("Just some text without any frontmatter.")
    assert result["content"] == "Just some text without any frontmatter."
    assert result["metadata"] == {}


def test_note_empty_content(client, campaign):
    """Creating a note with empty content should work fine."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Empty Note", "content": ""})
    assert r.status_code == 200
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{r.json()['id']}")
    assert r2.json()["content"] == ""


def test_note_no_links(client, campaign):
    """Note without wiki-links should return empty links list."""
    r = client.post(f"/api/campaigns/{campaign}/notes", json={"title": "Plain", "content": "No links here."})
    r2 = client.get(f"/api/campaigns/{campaign}/notes/{r.json()['id']}")
    assert r2.json()["links"] == []
