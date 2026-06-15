from sqlmodel import create_engine, SQLModel, Session
from app.core.config import get_campaign_dir

_engines: dict[str, object] = {}


def get_engine(slug: str):
    if slug not in _engines:
        db_path = get_campaign_dir(slug) / "campaign.sqlite"
        _engines[slug] = create_engine(f"sqlite:///{db_path}", echo=False)
    return _engines[slug]


def init_db(slug: str):
    from app.models import map_pin, campaign_map, session, secret, scene, dice, table, note  # noqa: F401
    from app.models import quick_note, event_log, threat_clock, faction  # noqa: F401
    engine = get_engine(slug)
    SQLModel.metadata.create_all(engine)
    return engine


def get_session(slug: str):
    engine = get_engine(slug)
    with Session(engine) as s:
        yield s


def clear_engines():
    for engine in _engines.values():
        engine.dispose()
    _engines.clear()
