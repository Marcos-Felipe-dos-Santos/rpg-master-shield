"""Tests for Phase 1.2: active sessions, quick notes, event log, threat clocks, factions, reputation."""
import pytest

# --- Active sessions ---
def test_create_and_activate_session(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "Sessão 04", "number": 4})
    assert r.status_code == 200
    sid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/sessions/{sid}/activate")
    assert r.status_code == 200
    assert r.json()["status"] == "active"

def test_get_active_session(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/activate")
    r = client.get(f"/api/campaigns/{campaign}/sessions/active")
    assert r.status_code == 200
    assert r.json()["status"] == "active"

def test_switch_active_session(client, campaign):
    r1 = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    r2 = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S2", "number": 2})
    s1, s2 = r1.json()["id"], r2.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{s1}/activate")
    client.post(f"/api/campaigns/{campaign}/sessions/{s2}/activate")
    r = client.get(f"/api/campaigns/{campaign}/sessions/active")
    assert r.json()["id"] == s2
    # S1 should no longer be active
    r = client.get(f"/api/campaigns/{campaign}/sessions/{s1}")
    assert r.json()["status"] == "planned"

def test_complete_session(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/activate")
    r = client.post(f"/api/campaigns/{campaign}/sessions/{sid}/complete")
    assert r.status_code == 200
    assert r.json()["status"] == "completed"

def test_no_active_session_returns_404(client, campaign):
    r = client.get(f"/api/campaigns/{campaign}/sessions/active")
    assert r.status_code == 404

# --- Quick notes ---
def test_create_quick_note(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "Jogadores chegaram ao porto", "type": "event"})
    assert r.status_code == 200
    assert r.json()["content"] == "Jogadores chegaram ao porto"
    assert r.json()["type"] == "event"

def test_list_quick_notes(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "Note 1"})
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "Note 2", "type": "todo"})
    r = client.get(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes")
    assert len(r.json()) == 2

def test_filter_quick_notes_by_type(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "A", "type": "note"})
    client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "B", "type": "todo"})
    r = client.get(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes?type=todo")
    assert len(r.json()) == 1
    assert r.json()[0]["type"] == "todo"

def test_delete_quick_note(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "Temp"})
    nid = r.json()["id"]
    r = client.delete(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes/{nid}")
    assert r.status_code == 200

def test_invalid_quick_note_type(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/sessions/{sid}/quick-notes", json={"content": "X", "type": "invalid"})
    assert r.status_code == 400

# --- Event log ---
def test_create_event_log(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "Sessão iniciada", "event_type": "session_event"})
    assert r.status_code == 200
    assert r.json()["title"] == "Sessão iniciada"

def test_list_event_log(client, campaign):
    client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "E1"})
    client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "E2"})
    r = client.get(f"/api/campaigns/{campaign}/event-log")
    assert len(r.json()) >= 2

def test_event_log_by_session(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sid = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "E1", "session_id": sid})
    client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "E2"})  # no session
    r = client.get(f"/api/campaigns/{campaign}/sessions/{sid}/event-log")
    assert len(r.json()) == 1

def test_invalid_event_type(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/event-log", json={"title": "X", "event_type": "bad"})
    assert r.status_code == 400

# --- Threat clocks ---
def test_create_threat_clock(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "Guarda descobre", "max_value": 6})
    assert r.status_code == 200
    assert r.json()["max_value"] == 6
    assert r.json()["current_value"] == 0

def test_advance_clock(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "Test", "max_value": 4})
    cid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks/{cid}/advance")
    assert r.json()["current_value"] == 1

def test_clock_cannot_exceed_max(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "T", "max_value": 2, "current_value": 2})
    cid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks/{cid}/advance")
    assert r.status_code == 400

def test_clock_cannot_go_below_zero(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "T", "max_value": 4})
    cid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks/{cid}/reduce")
    assert r.status_code == 400

def test_reduce_clock(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "T", "max_value": 4, "current_value": 3})
    cid = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks/{cid}/reduce")
    assert r.json()["current_value"] == 2

def test_complete_clock(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "T", "max_value": 4})
    cid = r.json()["id"]
    r = client.put(f"/api/campaigns/{campaign}/threat-clocks/{cid}", json={"status": "completed"})
    assert r.json()["status"] == "completed"

def test_delete_clock(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "T", "max_value": 4})
    cid = r.json()["id"]
    r = client.delete(f"/api/campaigns/{campaign}/threat-clocks/{cid}")
    assert r.status_code == 200

# --- Factions ---
def test_create_faction(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "Guarda Portuária", "goal": "Manter a ordem"})
    assert r.status_code == 200, r.json()
    assert r.json()["name"] == "Guarda Portuária"

def test_update_faction(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    fid = r.json()["id"]
    r = client.put(f"/api/campaigns/{campaign}/factions/{fid}", json={"status": "hostile"})
    assert r.json()["status"] == "hostile"

def test_delete_faction(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    fid = r.json()["id"]
    r = client.delete(f"/api/campaigns/{campaign}/factions/{fid}")
    assert r.status_code == 200

# --- Reputation ---
def test_initial_reputation_is_neutral(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    reps = client.get(f"/api/campaigns/{campaign}/factions/reputations").json()
    f_rep = [x for x in reps if x["faction_name"] == "F1"]
    assert len(f_rep) == 1
    assert f_rep[0]["value"] == 0
    assert f_rep[0]["label"] == "neutral"

def test_update_reputation(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    fid = r.json()["id"]
    r = client.put(f"/api/campaigns/{campaign}/factions/{fid}/reputation", json={"value": 3, "notes": "Helped them"})
    assert r.json()["value"] == 3
    assert r.json()["label"] == "allied"

def test_reputation_min_bound(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    fid = r.json()["id"]
    r = client.put(f"/api/campaigns/{campaign}/factions/{fid}/reputation", json={"value": -6})
    assert r.status_code == 400

def test_reputation_max_bound(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/factions", json={"name": "F1"})
    fid = r.json()["id"]
    r = client.put(f"/api/campaigns/{campaign}/factions/{fid}/reputation", json={"value": 6})
    assert r.status_code == 400

# --- Isolation ---
def test_quick_notes_isolation(client, campaign, campaign_b):
    r = client.post(f"/api/campaigns/{campaign}/sessions", json={"title": "S1", "number": 1})
    sa = r.json()["id"]
    r = client.post(f"/api/campaigns/{campaign_b}/sessions", json={"title": "S1", "number": 1})
    sb = r.json()["id"]
    client.post(f"/api/campaigns/{campaign}/sessions/{sa}/quick-notes", json={"content": "A"})
    client.post(f"/api/campaigns/{campaign_b}/sessions/{sb}/quick-notes", json={"content": "B"})
    ra = client.get(f"/api/campaigns/{campaign}/sessions/{sa}/quick-notes").json()
    rb = client.get(f"/api/campaigns/{campaign_b}/sessions/{sb}/quick-notes").json()
    assert len(ra) == 1 and ra[0]["content"] == "A"
    assert len(rb) == 1 and rb[0]["content"] == "B"

def test_factions_isolation(client, campaign, campaign_b):
    client.post(f"/api/campaigns/{campaign}/factions", json={"name": "FA"})
    client.post(f"/api/campaigns/{campaign_b}/factions", json={"name": "FB"})
    fa = client.get(f"/api/campaigns/{campaign}/factions").json()
    fb = client.get(f"/api/campaigns/{campaign_b}/factions").json()
    names_a = [f["name"] for f in fa]
    names_b = [f["name"] for f in fb]
    assert "FA" in names_a and "FB" not in names_a
    assert "FB" in names_b and "FA" not in names_b

def test_threat_clocks_isolation(client, campaign, campaign_b):
    client.post(f"/api/campaigns/{campaign}/threat-clocks", json={"title": "CA", "max_value": 4})
    client.post(f"/api/campaigns/{campaign_b}/threat-clocks", json={"title": "CB", "max_value": 4})
    ca = client.get(f"/api/campaigns/{campaign}/threat-clocks").json()
    cb = client.get(f"/api/campaigns/{campaign_b}/threat-clocks").json()
    assert len(ca) == 1 and ca[0]["title"] == "CA"
    assert len(cb) == 1 and cb[0]["title"] == "CB"
