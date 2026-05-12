"""Task 4 — Dice roller robustness: invalid inputs must return 400 with clear messages."""
import pytest
from app.dice.roller import parse


# --- Unit tests for the parser ---

def test_empty_string():
    with pytest.raises(ValueError, match="Invalid dice notation"):
        parse("")


def test_abc():
    with pytest.raises(ValueError, match="Invalid dice notation"):
        parse("abc")


def test_1d_incomplete():
    with pytest.raises(ValueError, match="Invalid dice notation"):
        parse("1d")


def test_d_alone():
    with pytest.raises(ValueError, match="Invalid dice notation"):
        parse("d")


def test_huge_dice():
    """999999d999999 should be rejected: count >100."""
    with pytest.raises(ValueError, match="Dice count must be 1–100"):
        parse("999999d999999")


def test_double_plus():
    """1d20++5 should be rejected: invalid notation."""
    with pytest.raises(ValueError, match="Invalid dice notation"):
        parse("1d20++5")


def test_1d0():
    """1d0 should be rejected: sides must be ≥2."""
    with pytest.raises(ValueError, match="Dice sides must be 2–100"):
        parse("1d0")


def test_0d20():
    """0d20 should be rejected: count must be ≥1."""
    with pytest.raises(ValueError, match="Dice count must be 1–100"):
        parse("0d20")


def test_1d1():
    """1d1 should be rejected: sides must be ≥2."""
    with pytest.raises(ValueError, match="Dice sides must be 2–100"):
        parse("1d1")


def test_negative_modifier_ok():
    """Negative modifier like 1d20-3 should parse fine."""
    c, s, m = parse("1d20-3")
    assert c == 1 and s == 20 and m == -3


# --- API-level tests: must return 400, not 500 ---

def test_api_empty_expression(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": ""})
    assert r.status_code == 400


def test_api_abc(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "abc"})
    assert r.status_code == 400


def test_api_1d(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "1d"})
    assert r.status_code == 400


def test_api_huge_dice(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "999999d999999"})
    assert r.status_code == 400


def test_api_double_plus(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "1d20++5"})
    assert r.status_code == 400


def test_api_0d20(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "0d20"})
    assert r.status_code == 400


def test_api_1d0(client, campaign):
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "1d0"})
    assert r.status_code == 400


def test_api_eval_injection(client, campaign):
    """Attempting code injection should return 400."""
    r = client.post(f"/api/campaigns/{campaign}/dice/roll", json={"expression": "__import__('os').system('ls')"})
    assert r.status_code == 400
