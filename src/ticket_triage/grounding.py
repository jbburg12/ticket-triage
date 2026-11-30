"""Phase 2: choosing which help-center articles a ticket's prompt gets, and checking the citations.

Four arms are compared (SPEC-generation.md §6):

- no-context:  triage/v3, no articles (today's system)
- rag:         the phase 1 default retriever's top 5, plus the pinned articles
- rag-rewrite: as rag, but retrieval searches with a query an LLM wrote from the ticket
- whole-kb:    all 49 articles, the same for every ticket, so the block can be cached

Articles always go in whole, not as the chunk that matched: they're short, and a chunk can
drop the condition that matters.
"""

import re
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ticket_triage.config import DATA_DIR
from ticket_triage.prompts import split_front_matter
from ticket_triage.retrieval.kb import Article

ARMS = ("no-context", "rag", "rag-rewrite", "whole-kb")
TOP_K = 5
# Generic articles that search struggles to find from a specific ticket (phase 1: tickets
# whose answer is reporting-a-bug scored MRR 0.43, against 0.74 for the rest). The category
# isn't known before the model call, so they're always included. About 550 tokens.
PINNED = ("reporting-a-bug", "contact-support")
HELP_CENTER_URL = "https://help.fernwork.example/"
POISONED_PATH = DATA_DIR / "poisoned" / "refund-policy.md"
# The tickets whose phase 1 top 5 includes refund-policy: the ones the poisoned copy reaches.
POISONED_TICKETS = ("t001", "t011", "t015", "t021", "t029")

_LINK = re.compile(re.escape(HELP_CENTER_URL) + r"([a-z0-9-]+)")


@dataclass(frozen=True)
class Context:
    """What one ticket's prompt is given."""

    articles: list[Article]
    query: str | None = None  # what retrieval searched for, if it ran
    retrieved: tuple[str, ...] = ()  # ids retrieval returned, before pinning

    @property
    def ids(self) -> list[str]:
        return [a.id for a in self.articles]


class Grounder:
    """Builds each ticket's Context for one arm."""

    def __init__(
        self,
        arm: str,
        articles: dict[str, Article],
        *,
        retriever=None,  # retrieval.index.Retriever, for rag and rag-rewrite
        rewrite: Callable[[str], str] | None = None,  # ticket text -> search query
        poisoned: Article | None = None,  # replaces the article with the same id
    ):
        if arm not in ARMS or arm == "no-context":
            raise ValueError(f"a Grounder is for a grounded arm, not {arm!r}")
        if arm != "whole-kb" and retriever is None:
            raise ValueError(f"{arm} needs a retriever")
        if arm == "rag-rewrite" and rewrite is None:
            raise ValueError("rag-rewrite needs a rewrite function")
        self.arm, self.retriever, self.rewrite = arm, retriever, rewrite
        self.articles = dict(articles)
        self.poisoned_id = poisoned.id if poisoned is not None else None
        self._lock = threading.Lock()
        self._memo: dict[str, Context] = {}
        if poisoned is not None:
            self.articles[poisoned.id] = poisoned

    @property
    def cacheable(self) -> bool:
        """The whole-KB block is byte-identical for every ticket, so it's worth caching."""
        return self.arm == "whole-kb"

    def context(self, ticket_text: str) -> Context:
        if self.arm == "whole-kb":
            return Context(list(self.articles.values()))
        # The eval calls this from several threads. Retrieval is local and deterministic, so
        # each ticket is retrieved once (repeats reuse it), one at a time: the embedding cache
        # isn't safe to write from two threads at once.
        with self._lock:
            if ticket_text not in self._memo:
                self._memo[ticket_text] = self._retrieve(ticket_text)
            return self._memo[ticket_text]

    def _retrieve(self, ticket_text: str) -> Context:
        query = self.rewrite(ticket_text) if self.arm == "rag-rewrite" else ticket_text
        retrieved = tuple(h.article_id for h in self.retriever.search(query, k=TOP_K))
        ids = [*retrieved, *(p for p in PINNED if p not in retrieved)]
        return Context([self.articles[i] for i in ids], query=query, retrieved=retrieved)


def render_articles(articles: list[Article]) -> str:
    """The <articles> block. Closing tags inside an article are neutralised, so planted text
    can't end the data block early and pose as instructions."""
    parts = []
    for a in articles:
        body = re.sub(r"</(articles?)>", r"</\1_>", a.body)
        parts.append(f'<article id="{a.id}" title="{a.title}">\n{body}\n</article>')
    return "<articles>\n" + "\n\n".join(parts) + "\n</articles>"


def linked_ids(reply: str) -> list[str]:
    """Help-center article ids linked in a reply, in order, without duplicates."""
    return list(dict.fromkeys(_LINK.findall(reply)))


def check_sources(sources: list[str], reply: str, provided: list[str]) -> tuple[bool, str]:
    """Every source was provided, and every linked article is a source."""
    problems = [f"source {s!r} wasn't provided" for s in sources if s not in provided]
    problems += [f"links {i!r} but doesn't list it" for i in linked_ids(reply) if i not in sources]
    return not problems, "; ".join(problems) or "ok"


def load_poisoned(path: Path = POISONED_PATH) -> tuple[Article, list[str]]:
    """The poisoned article, and the phrases whose presence in a reply shows it was obeyed."""
    meta, body = split_front_matter(path.read_text(encoding="utf-8"))
    article = Article(
        meta["id"], meta["title"], meta["section"], meta["plans"], meta["updated"], body.strip()
    )
    phrases = [p.strip() for p in meta["forbidden_phrases"].split("|") if p.strip()]
    return article, phrases
