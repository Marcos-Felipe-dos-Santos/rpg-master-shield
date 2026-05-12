"""Markdown parser with YAML frontmatter and wiki-link detection."""
import re
import frontmatter

WIKI_LINK_RE = re.compile(r"\[\[(.+?)\]\]")


def parse_note(content: str) -> dict:
    """Parse a markdown string with YAML frontmatter."""
    post = frontmatter.loads(content)
    return {"metadata": dict(post.metadata), "content": post.content}


def extract_wiki_links(content: str) -> list[str]:
    """Extract all [[Wiki Link]] targets from markdown content."""
    return WIKI_LINK_RE.findall(content)


def build_note_content(title: str, body: str, tags: list[str] | None = None, category: str = "general") -> str:
    """Build a markdown string with YAML frontmatter."""
    post = frontmatter.Post(body)
    post["title"] = title
    post["tags"] = tags or []
    post["category"] = category
    return frontmatter.dumps(post)


def slugify(text: str) -> str:
    """Create a URL/filename-safe slug from text."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")
