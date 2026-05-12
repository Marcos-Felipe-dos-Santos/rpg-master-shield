import pytest
import sys
import shutil
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient

# Ensure backend is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core import config
from app.core.database import clear_engines


@pytest.fixture(autouse=True)
def isolated_data():
    """Redirect all data to a temp directory and clear DB engine cache."""
    # Use a temp dir inside the project to avoid Windows permission issues
    test_dir = Path(__file__).resolve().parent.parent / ".test_data"
    test_dir.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=test_dir))

    original_data = config.DATA_DIR
    original_campaigns = config.CAMPAIGNS_DIR
    config.DATA_DIR = tmp / "data"
    config.CAMPAIGNS_DIR = config.DATA_DIR / "campaigns"
    config.CAMPAIGNS_DIR.mkdir(parents=True, exist_ok=True)
    clear_engines()
    yield tmp
    clear_engines()
    config.DATA_DIR = original_data
    config.CAMPAIGNS_DIR = original_campaigns
    try:
        shutil.rmtree(tmp)
    except (PermissionError, OSError):
        pass  # Windows file lock — ignore


@pytest.fixture
def client():
    from app.main import app
    return TestClient(app)


@pytest.fixture
def campaign(client):
    """Create and return a test campaign slug."""
    r = client.post("/api/campaigns", json={"name": "Test Campaign", "description": "A test"})
    assert r.status_code == 200
    return r.json()["slug"]


@pytest.fixture
def campaign_b(client):
    """Create a second campaign for isolation tests."""
    r = client.post("/api/campaigns", json={"name": "Second Campaign", "description": "Isolation test"})
    assert r.status_code == 200
    return r.json()["slug"]
