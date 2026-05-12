"""Note management service — files + SQLite index."""
import json
from pathlib import Path
from datetime import datetime, timezone
from sqlmodel import Session, select

from app.core.config import get_campaign_dir
from app.core.database import get_engine
from app.markdown.parser import parse_note, extract_wiki_links, build_note_content, slugify
from app.models.note import NoteIndex, NoteResponse


def _notes_dir(slug: str) -> Path:
    d = get_campaign_dir(slug) / "notes"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _get_session(slug: str):
    return Session(get_engine(slug))


def create_note(campaign: str, title: str, content: str = "", category: str = "general", tags: list[str] | None = None) -> NoteResponse:
    tags = tags or []
    note_slug = slugify(title)
    if not note_slug:
        raise ValueError("Title produces empty slug")
    md = build_note_content(title, content, tags, category)
    path = _notes_dir(campaign) / f"{note_slug}.md"
    path.write_text(md, encoding="utf-8")
    now = datetime.now(timezone.utc)
    with _get_session(campaign) as session:
        idx = NoteIndex(title=title, slug=note_slug, category=category, tags=json.dumps(tags), created_at=now, updated_at=now)
        session.add(idx)
        session.commit()
        session.refresh(idx)
        links = extract_wiki_links(content)
        return NoteResponse(id=idx.id, title=title, slug=note_slug, category=category, tags=tags, content=content, links=links, created_at=now.isoformat(), updated_at=now.isoformat())


def get_note(campaign: str, note_id: int) -> NoteResponse:
    with _get_session(campaign) as session:
        idx = session.get(NoteIndex, note_id)
        if not idx:
            raise FileNotFoundError(f"Note {note_id} not found")
        path = _notes_dir(campaign) / f"{idx.slug}.md"
        if not path.exists():
            raise FileNotFoundError(f"Note file {idx.slug}.md not found")
        parsed = parse_note(path.read_text(encoding="utf-8"))
        links = extract_wiki_links(parsed["content"])
        tags = json.loads(idx.tags) if idx.tags else []
        return NoteResponse(id=idx.id, title=idx.title, slug=idx.slug, category=idx.category, tags=tags, content=parsed["content"], links=links, created_at=idx.created_at.isoformat(), updated_at=idx.updated_at.isoformat())


def list_notes(campaign: str) -> list[dict]:
    with _get_session(campaign) as session:
        items = session.exec(select(NoteIndex)).all()
        return [{"id": i.id, "title": i.title, "slug": i.slug, "category": i.category, "tags": json.loads(i.tags) if i.tags else [], "created_at": i.created_at.isoformat(), "updated_at": i.updated_at.isoformat()} for i in items]


def update_note(campaign: str, note_id: int, title: str | None = None, content: str | None = None, category: str | None = None, tags: list[str] | None = None) -> NoteResponse:
    with _get_session(campaign) as session:
        idx = session.get(NoteIndex, note_id)
        if not idx:
            raise FileNotFoundError(f"Note {note_id} not found")
        old_path = _notes_dir(campaign) / f"{idx.slug}.md"
        if title is not None:
            idx.title = title
        if category is not None:
            idx.category = category
        if tags is not None:
            idx.tags = json.dumps(tags)
        # Read current content if not updating it
        if content is None and old_path.exists():
            parsed = parse_note(old_path.read_text(encoding="utf-8"))
            content = parsed["content"]
        elif content is None:
            content = ""
        cur_tags = json.loads(idx.tags) if idx.tags else []
        md = build_note_content(idx.title, content, cur_tags, idx.category)
        old_path.write_text(md, encoding="utf-8")
        idx.updated_at = datetime.now(timezone.utc)
        session.add(idx)
        session.commit()
        session.refresh(idx)
        links = extract_wiki_links(content)
        return NoteResponse(id=idx.id, title=idx.title, slug=idx.slug, category=idx.category, tags=cur_tags, content=content, links=links, created_at=idx.created_at.isoformat(), updated_at=idx.updated_at.isoformat())


def delete_note(campaign: str, note_id: int) -> bool:
    with _get_session(campaign) as session:
        idx = session.get(NoteIndex, note_id)
        if not idx:
            raise FileNotFoundError(f"Note {note_id} not found")
        path = _notes_dir(campaign) / f"{idx.slug}.md"
        if path.exists():
            path.unlink()
        session.delete(idx)
        session.commit()
        return True
