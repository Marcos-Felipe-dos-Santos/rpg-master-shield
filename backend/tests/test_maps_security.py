"""Security tests for map upload and file serving endpoints.

Covers:
- Path traversal attempts on GET /maps/{filename}
- Upload extension whitelist
- Upload filename sanitization
- Upload size limit
"""
import io
import pytest


# ---------------------------------------------------------------------------
# GET /maps/{filename} — path traversal
# ---------------------------------------------------------------------------

def test_get_map_path_traversal_dotdot_slash(client, campaign):
    """..%2F.. in filename: Starlette routing rejects before handler — already safe."""
    r = client.get(f"/api/campaigns/{campaign}/maps/..%2F..%2Fcampaign.sqlite")
    assert r.status_code in (400, 404)


def test_get_map_path_traversal_backslash(client, campaign):
    """Windows backslash: Starlette routing rejects before handler — already safe."""
    r = client.get(f"/api/campaigns/{campaign}/maps/..\\..\\campaign.sqlite")
    assert r.status_code in (400, 404)


def test_get_map_path_traversal_double_dot(client, campaign):
    """'..' in URL path is normalized by Starlette to the parent route before our handler runs.

    Result is the campaign endpoint (200 JSON) or 404 — no raw file data ever served.
    The handler's two-layer path defense provides additional depth for any future vector.
    """
    r = client.get(f"/api/campaigns/{campaign}/maps/..")
    # Starlette normalizes /maps/.. → hits a different route; no file data can leak
    assert r.status_code != 500
    if r.status_code == 200:
        assert "application/json" in r.headers.get("content-type", "")


# ---------------------------------------------------------------------------
# POST /maps/upload — extension whitelist
# ---------------------------------------------------------------------------

def test_upload_rejects_exe(client, campaign):
    """Executables must be rejected with 400."""
    data = {"file": ("evil.exe", io.BytesIO(b"MZ"), "application/octet-stream")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 400


def test_upload_rejects_html(client, campaign):
    """HTML files (XSS vector) must be rejected with 400."""
    data = {"file": ("page.html", io.BytesIO(b"<script>alert(1)</script>"), "text/html")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 400


def test_upload_accepts_png(client, campaign):
    """PNG must be accepted."""
    data = {"file": ("map.png", io.BytesIO(b"\x89PNG\r\n\x1a\n"), "image/png")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 200


def test_upload_accepts_jpg(client, campaign):
    """JPEG must be accepted."""
    data = {"file": ("map.jpg", io.BytesIO(b"\xff\xd8\xff"), "image/jpeg")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 200


def test_upload_accepts_webp(client, campaign):
    """WebP must be accepted."""
    data = {"file": ("map.webp", io.BytesIO(b"RIFF"), "image/webp")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 200


def test_upload_accepts_svg(client, campaign):
    """SVG must be accepted (local-first, low risk)."""
    data = {"file": ("map.svg", io.BytesIO(b"<svg/>"), "image/svg+xml")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 200


# ---------------------------------------------------------------------------
# POST /maps/upload — filename sanitization
# ---------------------------------------------------------------------------

def test_upload_sanitizes_traversal_filename(client, campaign):
    """../evil.png filename must be sanitized — stored as 'evil.png', not at traversal path."""
    data = {"file": ("../evil.png", io.BytesIO(b"\x89PNG"), "image/png")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    if r.status_code == 200:
        stored_name = r.json()["filename"]
        assert "/" not in stored_name
        assert "\\" not in stored_name
        assert stored_name != "../evil.png"
    else:
        assert r.status_code == 400


def test_upload_sanitizes_backslash_filename(client, campaign):
    """..\\evil.png filename must be sanitized."""
    data = {"file": ("..\\evil.png", io.BytesIO(b"\x89PNG"), "image/png")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    if r.status_code == 200:
        stored_name = r.json()["filename"]
        assert "/" not in stored_name
        assert "\\" not in stored_name
    else:
        assert r.status_code == 400


# ---------------------------------------------------------------------------
# POST /maps/upload — size limit (~20 MB)
# ---------------------------------------------------------------------------

def test_upload_rejects_oversized_file(client, campaign):
    """Files larger than 20 MB must be rejected with 413."""
    big = io.BytesIO(b"x" * (21 * 1024 * 1024))
    data = {"file": ("big.png", big, "image/png")}
    r = client.post(f"/api/campaigns/{campaign}/maps/upload", files=data)
    assert r.status_code == 413
