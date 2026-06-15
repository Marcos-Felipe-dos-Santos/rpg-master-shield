import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
DATA_DIR = BASE_DIR / "data"
CAMPAIGNS_DIR = DATA_DIR / "campaigns"

NOTE_SUBDIRS = ["locations", "npcs", "factions", "sessions", "secrets", "scenes", "tables"]

# Caracteres que NUNCA aparecem em slugs gerados por slugify() e que podem
# habilitar traversal de path ou injeção. Abordagem de blocklist preserva
# letras Unicode (é, ã, ç) que slugify() aceita via \w.
# Bloqueados: . / \ % : controlchars espaço underscore e maiúsculas.
_SLUG_DANGEROUS_RE = re.compile(r'[./\\%:\x00-\x1f\x7f\s_A-Z]')

# Comprimento máximo seguro para Windows MAX_PATH=260 com diretório base.
_SLUG_MAX_LEN = 64


class InvalidCampaignIdError(ValueError):
    pass


def get_campaign_dir(slug: str) -> Path:
    if (
        not slug
        or len(slug) > _SLUG_MAX_LEN
        or slug[0] == "-"
        or _SLUG_DANGEROUS_RE.search(slug)
    ):
        raise InvalidCampaignIdError(f"Invalid campaign ID: {slug!r}")
    candidate = CAMPAIGNS_DIR / slug
    # Defense-in-depth: garante que o path resolvido não escapa da raiz de campanhas.
    if not candidate.resolve().is_relative_to(CAMPAIGNS_DIR.resolve()):
        raise InvalidCampaignIdError(f"Invalid campaign ID: {slug!r}")
    return candidate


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
