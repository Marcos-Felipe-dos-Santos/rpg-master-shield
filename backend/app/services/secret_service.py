"""Secret management service."""
from datetime import datetime, timezone
from sqlmodel import Session, select
from app.core.database import get_engine
from app.models.secret import Secret, SecretCreate, SecretUpdate, SECRET_STATUSES


def _session(slug: str):
    return Session(get_engine(slug))


def create_secret(campaign: str, data: SecretCreate) -> Secret:
    if data.status not in SECRET_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        sec = Secret(**data.model_dump(), created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc))
        s.add(sec)
        s.commit()
        s.refresh(sec)
        return sec


def list_secrets(campaign: str) -> list[Secret]:
    with _session(campaign) as s:
        return list(s.exec(select(Secret)).all())


def get_secret(campaign: str, secret_id: int) -> Secret:
    with _session(campaign) as s:
        sec = s.get(Secret, secret_id)
        if not sec:
            raise FileNotFoundError(f"Secret {secret_id} not found")
        return sec


def update_secret(campaign: str, secret_id: int, data: SecretUpdate) -> Secret:
    if data.status is not None and data.status not in SECRET_STATUSES:
        raise ValueError(f"Invalid status: {data.status}")
    with _session(campaign) as s:
        sec = s.get(Secret, secret_id)
        if not sec:
            raise FileNotFoundError(f"Secret {secret_id} not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(sec, k, v)
        sec.updated_at = datetime.now(timezone.utc)
        s.add(sec)
        s.commit()
        s.refresh(sec)
        return sec


def delete_secret(campaign: str, secret_id: int) -> bool:
    with _session(campaign) as s:
        sec = s.get(Secret, secret_id)
        if not sec:
            raise FileNotFoundError(f"Secret {secret_id} not found")
        s.delete(sec)
        s.commit()
        return True
