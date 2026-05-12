"""Scene management service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.scene import Scene, SceneCreate, SceneUpdate, SCENE_STATUSES


def _session(slug: str):
    return Session(get_engine(slug))


def create_scene(campaign: str, data: SceneCreate) -> Scene:
    if data.status not in SCENE_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        sc = Scene(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(sc)
        s.commit()
        s.refresh(sc)
        return sc


def list_scenes(campaign: str) -> list[Scene]:
    with _session(campaign) as s:
        return list(s.exec(select(Scene)).all())


def get_scene(campaign: str, scene_id: int) -> Scene:
    with _session(campaign) as s:
        sc = s.get(Scene, scene_id)
        if not sc:
            raise FileNotFoundError(f"Scene {scene_id} not found")
        return sc


def update_scene(campaign: str, scene_id: int, data: SceneUpdate) -> Scene:
    if data.status is not None and data.status not in SCENE_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        sc = s.get(Scene, scene_id)
        if not sc:
            raise FileNotFoundError(f"Scene {scene_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(sc, k, v)
        sc.updated_at = datetime.now(timezone.utc)
        s.add(sc)
        s.commit()
        s.refresh(sc)
        return sc


def delete_scene(campaign: str, scene_id: int) -> bool:
    with _session(campaign) as s:
        sc = s.get(Scene, scene_id)
        if not sc:
            raise FileNotFoundError(f"Scene {scene_id} not found")
        s.delete(sc)
        s.commit()
        return True
