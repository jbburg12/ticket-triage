"""Split articles into chunks: the units that get indexed and searched.

Three strategies, compared in the retrieval eval (SPEC-retrieval.md §6):

- whole:   one chunk per article. Simple, but a long page's score is diluted by everything
           else on it.
- heading: one chunk per `##` section, plus the intro before the first heading.
- fixed:   windows of a fixed number of words that overlap, ignoring the structure.

Every chunk starts with the article title (and the section heading, if any), so a short
section like "## Workaround" still says what it's about. This is called a contextual chunk
header, and it's cheap and almost always helps.
"""

import re
from dataclasses import dataclass

from ticket_triage.retrieval.kb import Article

# ~200 tokens with ~40 overlap, counting words: English text averages ~1.3 tokens per word.
FIXED_WORDS = 150
FIXED_OVERLAP = 30

_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")


@dataclass(frozen=True)
class Chunk:
    id: str  # "<article id>#<n>"
    article_id: str
    heading: str  # the `##` heading, or "" for the intro or a whole article
    text: str  # what gets indexed, header included


def plain(markdown: str) -> str:
    """Markdown links become their text: "[report it](reporting-a-bug)" -> "report it".
    Otherwise the link targets' words ("reporting", "bug") would count as article text."""
    return _LINK.sub(r"\1", markdown)


def chunk_whole(article: Article) -> list[Chunk]:
    return [Chunk(f"{article.id}#0", article.id, "", f"{article.title}\n\n{plain(article.body)}")]


def chunk_by_heading(article: Article) -> list[Chunk]:
    sections: list[tuple[str, list[str]]] = [("", [])]
    for line in plain(article.body).splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        else:
            sections[-1][1].append(line)
    chunks = []
    for heading, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        header = f"{article.title}: {heading}" if heading else article.title
        chunks.append(
            Chunk(f"{article.id}#{len(chunks)}", article.id, heading, f"{header}\n\n{body}")
        )
    return chunks


def chunk_fixed(
    article: Article, size: int = FIXED_WORDS, overlap: int = FIXED_OVERLAP
) -> list[Chunk]:
    words = plain(article.body).split()
    step = size - overlap
    chunks = []
    for start in range(0, max(len(words) - overlap, 1), step):
        window = " ".join(words[start : start + size])
        chunks.append(
            Chunk(f"{article.id}#{len(chunks)}", article.id, "", f"{article.title}\n\n{window}")
        )
    return chunks


CHUNKERS = {"whole": chunk_whole, "heading": chunk_by_heading, "fixed": chunk_fixed}


def chunk_all(articles: dict[str, Article], strategy: str) -> list[Chunk]:
    return [c for a in articles.values() for c in CHUNKERS[strategy](a)]
