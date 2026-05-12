from app.dice.roller import parse, roll


def test_parse_d20():
    c, s, m = parse("d20")
    assert c == 1 and s == 20 and m == 0


def test_parse_1d20_plus_5():
    c, s, m = parse("1d20+5")
    assert c == 1 and s == 20 and m == 5


def test_parse_2d6_plus_3():
    c, s, m = parse("2d6+3")
    assert c == 2 and s == 6 and m == 3


def test_parse_d100():
    c, s, m = parse("d100")
    assert c == 1 and s == 100 and m == 0


def test_roll_d20_range():
    for _ in range(50):
        r = roll("d20")
        assert 1 <= r["total"] <= 20


def test_roll_1d20_plus_5_range():
    for _ in range(50):
        r = roll("1d20+5")
        assert 6 <= r["total"] <= 25


def test_roll_2d6_plus_3_range():
    for _ in range(50):
        r = roll("2d6+3")
        assert 5 <= r["total"] <= 15
        assert len(r["rolls"]) == 2


def test_roll_advantage():
    r = roll("d20", "advantage")
    assert r["mode"] == "advantage"
    assert r["details"] is not None
    assert "roll1" in r["details"]
    assert "roll2" in r["details"]


def test_roll_disadvantage():
    r = roll("d20", "disadvantage")
    assert r["mode"] == "disadvantage"
    assert r["details"] is not None


def test_roll_via_api(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "d20", "mode": "normal"})
    assert r.status_code == 200
    assert 1 <= r.json()["total"] <= 20


def test_roll_history(client, campaign):
    client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "d20"})
    client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "2d6+3"})
    r = client.get(f"/api/campaigns/{campaign}/dice/history")
    assert len(r.json()) == 2


def test_invalid_dice_rejected(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "eval('bad')"})
    assert r.status_code == 400
