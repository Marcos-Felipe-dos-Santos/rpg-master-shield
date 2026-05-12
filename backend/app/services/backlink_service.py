"""Backlink detection service."""
from pathlib import Path
from app.core.config import get_campaign_dir
from app.markdown.parser import extract_wiki_links, parse_note


def get_backlinks(campaign: str, note_id: int) -> list[dict]:
    """Find all notes that link to the given note via [[wiki-links]]."""
    from app.services.note_service import get_note
    target = get_note(campaign, note_id)
    target_title = target.title
    target_slug = target.slug

    notes_dir = get_campaign_dir(campaign) / "notes"
    backlinks = []
    if not notes_dir.exists():
        return backlinks

    for md_file in notes_dir.glob("*.md"):
        content = md_file.read_text(encoding="utf-8")
        parsed = parse_note(content)
        links = extract_wiki_links(parsed["content"])
        # Check if any link matches the target title or slug
        for link in links:
            link_lower = link.lower().strip()
            if link_lower == target_title.lower() or link_lower == target_slug.lower():
                meta = parsed["metadata"]
                backlinks.append({
                    "title": meta.get("title", md_file.stem),
                    "slug": md_file.stem,
                    "file": md_file.name,
                })
                break
    return backlinks
