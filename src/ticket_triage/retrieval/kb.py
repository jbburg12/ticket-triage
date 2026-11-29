"""Load the help-center articles in kb/: one Markdown file per article, with front matter.

---
id: lost-2fa-device
title: Lost your phone or 2FA device
section: sign-in-and-security
plans: all
updated: 2026-09-14
---
If you can't get a two-factor code...
"""

from dataclasses import dataclass
from pathlib import Path

from ticket_triage.config import KB_DIR
from ticket_triage.prompts import split_front_matter

SECTIONS = (
    "getting-started",
    "reports-files-data",
    "invoicing-clients",
    "subscription",
    "sign-in-and-security",
    "help-and-contact",
)
REQUIRED_KEYS = {"id", "title", "section", "plans", "updated"}


@dataclass(frozen=True)
class Article:
    id: str
    title: str
    section: str
    plans: str
    updated: str
    body: str


def load_articles(kb_dir: Path = KB_DIR) -> dict[str, Article]:
    """All articles, keyed by id, in a stable (alphabetical) order. Raises on a malformed file."""
    articles = {}
    for path in sorted(kb_dir.glob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        missing = REQUIRED_KEYS - meta.keys()
        if missing:
            raise ValueError(f"{path.name}: front matter is missing {sorted(missing)}")
        if meta["id"] != path.stem:
            raise ValueError(f"{path.name}: id {meta['id']!r} doesn't match the file name")
        if meta["section"] not in SECTIONS:
            raise ValueError(f"{path.name}: unknown section {meta['section']!r}")
        articles[meta["id"]] = Article(**{k: meta[k] for k in REQUIRED_KEYS}, body=body.strip())
    return articles
