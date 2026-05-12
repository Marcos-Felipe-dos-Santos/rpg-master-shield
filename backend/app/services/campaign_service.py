"""Campaign management service."""
import yaml
from pathlib import Path
from datetime import datetime, timezone

from app.core import config as cfg
from app.core.config import ensure_campaign_dirs, get_campaign_dir
from app.core.database import init_db
from app.markdown.parser import slugify
from app.models.campaign import CampaignMeta


def create_campaign(name: str, description: str = "", system: str = "D&D 5e") -> CampaignMeta:
    slug = slugify(name)
    if not slug:
        raise ValueError("Campaign name produces empty slug")
    campaign_dir = ensure_campaign_dirs(slug)
    now = datetime.now(timezone.utc).isoformat()
    meta = CampaignMeta(name=name, slug=slug, description=description, system=system, created_at=now, updated_at=now)
    yml_path = campaign_dir / "campaign.yml"
    yml_path.write_text(yaml.dump(meta.model_dump(), allow_unicode=True, default_flow_style=False), encoding="utf-8")
    init_db(slug)
    return meta


def list_campaigns() -> list[CampaignMeta]:
    cfg.CAMPAIGNS_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    for d in sorted(cfg.CAMPAIGNS_DIR.iterdir()):
        yml = d / "campaign.yml"
        if d.is_dir() and yml.exists():
            data = yaml.safe_load(yml.read_text(encoding="utf-8"))
            results.append(CampaignMeta(**data))
    return results


def get_campaign(slug: str) -> CampaignMeta:
    yml = get_campaign_dir(slug) / "campaign.yml"
    if not yml.exists():
        raise FileNotFoundError(f"Campaign '{slug}' not found")
    data = yaml.safe_load(yml.read_text(encoding="utf-8"))
    return CampaignMeta(**data)


def update_campaign(slug: str, name: str | None = None, description: str | None = None, system: str | None = None) -> CampaignMeta:
    meta = get_campaign(slug)
    if name is not None:
        meta.name = name
    if description is not None:
        meta.description = description
    if system is not None:
        meta.system = system
    meta.updated_at = datetime.now(timezone.utc).isoformat()
    yml = get_campaign_dir(slug) / "campaign.yml"
    yml.write_text(yaml.dump(meta.model_dump(), allow_unicode=True, default_flow_style=False), encoding="utf-8")
    return meta


def delete_campaign(slug: str) -> bool:
    import shutil
    d = get_campaign_dir(slug)
    if not d.exists():
        raise FileNotFoundError(f"Campaign '{slug}' not found")
    from app.core.database import clear_engines
    clear_engines()
    shutil.rmtree(d)
    return True
