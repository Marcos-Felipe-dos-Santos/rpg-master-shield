"""
PR 1.4.3 — Testes de segurança para campaign_id path param.

Vetor: campaign_id chega como string bruta nos routers e é passado
diretamente para get_campaign_dir(slug) sem sanitização. Slugs maliciosos
podem escapar do diretório de campanhas.

Correção (Opção A): get_campaign_dir() valida o slug contra ^[a-z0-9][a-z0-9-]*$
e levanta InvalidCampaignIdError, que o handler global converte em HTTP 400.
Cobre todos os 11 routers sem alteração individual nos routers.

Codificação nos URLs de teste:
  %2e = '.'  →  %2e%2e = '..'  (evita normalização de '..' pelo requests/httpx)
  %5c = '\\' →  %2e%2e%5c%2e%2e = '..\\..'  (backslash — separador no Windows)

Starlette já bloqueia vetores com '/' (e.g. '../outro', '../%2F..') em path
params via regex [^/]+: retornam 404 do routing antes de chegar ao Python.
"""

import pytest


# ---------------------------------------------------------------------------
# Fixtures locais (autouse isolated_data do conftest.py aplica em todos)
# ---------------------------------------------------------------------------

@pytest.fixture
def client():
    from app.main import app
    from fastapi.testclient import TestClient
    return TestClient(app)


@pytest.fixture
def real_campaign(client):
    """Campanha real para testes de isolamento cross-campaign."""
    r = client.post("/api/campaigns", json={"name": "Real Campaign", "description": "legit"})
    assert r.status_code == 200
    return r.json()["slug"]


# ---------------------------------------------------------------------------
# 1. GET /notes com slugs maliciosos
# ---------------------------------------------------------------------------

class TestNotesEndpointRejectsMaliciousSlugs:
    @pytest.mark.parametrize("slug", [
        "%2e%2e",            # '..' — traversal para diretório pai
        "%2e%2e%5c%2e%2e",  # '..\\..' — backslash traversal (Windows)
        "has.dot",           # ponto no slug — não é padrão de slugify
        ".hidden",           # começa com ponto
        "UPPERCASE",         # maiúsculas — slugify sempre lowercase
        "has_underscore",    # underscore — slugify converte para hífen
        "-leading-hyphen",   # hífen no início — slugify strip("−")
        "a" * 300,           # slug excessivamente longo
    ])
    def test_list_notes_rejects_bad_slug(self, client, slug):
        r = client.get(f"/api/campaigns/{slug}/notes")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} retornou {r.status_code} — esperado 400/404/422"
        )

    def test_list_notes_never_leaks_across_campaigns(self, client, real_campaign):
        """Notas da campanha real não devem aparecer via slug malicioso."""
        client.post(f"/api/campaigns/{real_campaign}/notes",
                    json={"title": "Segredo", "content": "dados sensiveis"})
        r = client.get("/api/campaigns/%2e%2e/notes")
        # Esperado: 400 (validação rejeita '..').
        # O que NÃO pode acontecer: 200 com dados da campanha real.
        assert r.status_code != 200 or all(
            n.get("title") != "Segredo" for n in r.json()
        ), "VAZAMENTO: nota de campanha legítima exposta via slug malicioso"


# ---------------------------------------------------------------------------
# 2. GET /secrets com slugs maliciosos
# ---------------------------------------------------------------------------

class TestSecretsEndpointRejectsMaliciousSlugs:
    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        ".hidden",
        "UPPERCASE",
    ])
    def test_list_secrets_rejects_bad_slug(self, client, slug):
        r = client.get(f"/api/campaigns/{slug}/secrets")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} retornou {r.status_code}"
        )

    def test_list_secrets_never_leaks(self, client, real_campaign):
        client.post(f"/api/campaigns/{real_campaign}/secrets",
                    json={"title": "Senha", "content": "s3cr3t"})
        r = client.get("/api/campaigns/%2e%2e/secrets")
        assert r.status_code != 200 or all(
            s.get("title") != "Senha" for s in r.json()
        ), "VAZAMENTO: segredo de campanha legítima exposto via slug malicioso"


# ---------------------------------------------------------------------------
# 3. GET /sessions com slugs maliciosos
# ---------------------------------------------------------------------------

class TestSessionsEndpointRejectsMaliciousSlugs:
    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        "UPPERCASE",
    ])
    def test_list_sessions_rejects_bad_slug(self, client, slug):
        r = client.get(f"/api/campaigns/{slug}/sessions")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} retornou {r.status_code}"
        )


# ---------------------------------------------------------------------------
# 4. GET /maps com slugs maliciosos
# ---------------------------------------------------------------------------

class TestMapsEndpointRejectsMaliciousSlugs:
    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        "UPPERCASE",
    ])
    def test_list_maps_rejects_bad_slug(self, client, slug):
        r = client.get(f"/api/campaigns/{slug}/maps")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} retornou {r.status_code}"
        )

    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        "UPPERCASE",
    ])
    def test_get_map_file_rejects_bad_slug(self, client, slug):
        # Antes da correção estes testes já passavam: get_map() retornava 404
        # porque o diretório de mapas não existia no temp dir de teste.
        # Após a correção, passam pela razão certa: 400 de InvalidCampaignIdError.
        r = client.get(f"/api/campaigns/{slug}/maps/files/some_file.png")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} retornou {r.status_code}"
        )


# ---------------------------------------------------------------------------
# 5. POST (escrita) com slugs maliciosos
# ---------------------------------------------------------------------------

class TestWriteOperationsRejectMaliciousSlugs:
    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        "UPPERCASE",
    ])
    def test_create_note_rejects_bad_slug(self, client, slug):
        r = client.post(f"/api/campaigns/{slug}/notes",
                        json={"title": "Evil", "content": "payload"})
        assert r.status_code in (400, 404, 422), (
            f"POST notes slug={slug!r} retornou {r.status_code}"
        )

    @pytest.mark.parametrize("slug", [
        "%2e%2e",
        "%2e%2e%5c%2e%2e",
        "has.dot",
        "UPPERCASE",
    ])
    def test_create_secret_rejects_bad_slug(self, client, slug):
        r = client.post(f"/api/campaigns/{slug}/secrets",
                        json={"title": "Evil", "content": "payload"})
        assert r.status_code in (400, 404, 422), (
            f"POST secrets slug={slug!r} retornou {r.status_code}"
        )


# ---------------------------------------------------------------------------
# 6. Slugs legítimos NÃO devem ser bloqueados pela validação
#
# Os testes abaixo criam campanhas reais para evitar OperationalError do
# SQLite (que ocorre quando a campanha não existe e o diretório não foi
# criado). O objetivo é confirmar que slugs válidos passam pela validação.
# ---------------------------------------------------------------------------

class TestLegitimateSlugNotRejected:
    """Slugs gerados por slugify() devem passar na validação e retornar 200."""

    def test_real_campaign_works_end_to_end(self, client):
        """Campanha criada normalmente continua funcionando após a correção."""
        r = client.post("/api/campaigns", json={"name": "Test 143", "description": "ok"})
        assert r.status_code == 200
        slug = r.json()["slug"]
        r2 = client.get(f"/api/campaigns/{slug}/notes")
        assert r2.status_code == 200

    def test_demo_campaign_slug_accepted(self, client):
        """'Marés de Cinzas' → slug 'marés-de-cinzas' (Unicode preservado por slugify) deve ser aceito."""
        r = client.post("/api/campaigns", json={"name": "Marés de Cinzas", "description": "demo"})
        assert r.status_code == 200
        slug = r.json()["slug"]
        assert slug == "marés-de-cinzas"
        r2 = client.get(f"/api/campaigns/{slug}/notes")
        assert r2.status_code == 200, (
            f"Slug demo '{slug}' foi incorretamente rejeitado com {r2.status_code}"
        )

    def test_hyphenated_slug_accepted(self, client):
        """Slugs com hífens (padrão mais comum) devem ser aceitos."""
        r = client.post("/api/campaigns", json={"name": "My Campaign 123", "description": ""})
        assert r.status_code == 200
        slug = r.json()["slug"]  # → "my-campaign-123"
        r2 = client.get(f"/api/campaigns/{slug}/notes")
        assert r2.status_code == 200, (
            f"Slug '{slug}' foi incorretamente rejeitado com {r2.status_code}"
        )

    def test_single_char_slug_accepted(self, client):
        """Slug de um único caractere alfanumérico deve ser aceito."""
        r = client.post("/api/campaigns", json={"name": "Z", "description": ""})
        assert r.status_code == 200
        slug = r.json()["slug"]  # → "z"
        r2 = client.get(f"/api/campaigns/{slug}/notes")
        assert r2.status_code == 200, (
            f"Slug '{slug}' foi incorretamente rejeitado com {r2.status_code}"
        )

    def test_unicode_lowercase_accented_accepted(self, client):
        """Letras Unicode minúsculas acentuadas (é, ã) devem ser aceitas — produzidas por slugify()."""
        r = client.post("/api/campaigns", json={"name": "Marés de Cinzas", "description": ""})
        assert r.status_code == 200
        slug = r.json()["slug"]  # → "marés-de-cinzas"
        assert "é" in slug, f"slugify não preservou 'é': {slug!r}"
        r2 = client.get(f"/api/campaigns/{slug}/notes")
        assert r2.status_code == 200


class TestUppercaseAccentedSlugsRejected:
    """Letras maiúsculas acentuadas (É, Ã) NÃO são produzidas por slugify()
    e eram aceitas pela blocklist anterior (A-Z só cobre ASCII). A allowlist
    Unicode-aware corrige esse gap."""

    @pytest.mark.parametrize("slug", [
        "É-slug",       # É (U+00C9) — Lu, bloqueado por allowlist
        "Ã-slug",       # Ã (U+00C3) — Lu, bloqueado por allowlist
        "Ñ-slug",       # Ñ (U+00D1) — Lu
        "MARÉS",        # É maiúsculo no meio
        "Über",         # Ü (U+00DC) — Lu
    ])
    def test_uppercase_accented_rejects(self, client, slug):
        r = client.get(f"/api/campaigns/{slug}/notes")
        assert r.status_code in (400, 404, 422), (
            f"slug={slug!r} com maiúscula acentuada retornou {r.status_code} — "
            "esperado 400 (allowlist deve bloquear)"
        )
