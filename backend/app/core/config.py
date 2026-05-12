from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
DATA_DIR = BASE_DIR / "data"
CAMPAIGNS_DIR = DATA_DIR / "campaigns"

NOTE_SUBDIRS = ["locations", "npcs", "factions", "sessions", "secrets", "scenes", "tables"]


def get_campaign_dir(slug: str) -> Path:
    return CAMPAIGNS_DIR / slug


def ensure_campaign_dirs(slug: str) -> Path:
    d = get_campaign_dir(slug)
    d.mkdir(parents=True, exist_ok=True)
    notes = d / "notes"
    notes.mkdir(exist_ok=True)
    for sub in NOTE_SUBDIRS:
        (notes / sub).mkdir(exist_ok=True)
    (d / "maps").mkdir(exist_ok=True)
    (d / "assets").mkdir(exist_ok=True)
    return d
