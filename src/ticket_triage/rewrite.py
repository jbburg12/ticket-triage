"""Phase 2's query rewrite: one small LLM call turns a ticket into a search query.

The ticket text is a poor search query: greetings, emotion, other languages and injected
instructions all get searched for too (phase 1: injection and non-English tickets retrieved
worst). The rewrite asks Haiku for a short English query instead.

Rewrites are cached on disk by prompt, model and exact ticket text, so the retrieval eval
and the RAG + rewrite arm search with the same queries, and each ticket is paid for once.
That also means repeats of the arm share one rewrite per ticket: run-to-run variation in the
rewrite itself isn't measured.
"""

import hashlib
import json
import threading
from pathlib import Path

import anthropic
from pydantic import BaseModel, ConfigDict

from ticket_triage.config import CACHE_DIR, DEFAULT_MODEL
from ticket_triage.llm import Parsed, structured_call
from ticket_triage.prompts import load_prompt
from ticket_triage.triage import wrap_ticket

REWRITE_PROMPT = "v1"
_SCHEMA = {
    "type": "object",
    "properties": {"query": {"type": "string"}},
    "required": ["query"],
    "additionalProperties": False,
}


class Rewrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str


class Rewriter:
    """Callable: ticket text -> search query. Falls back to the ticket text if the call fails,
    so a failed rewrite degrades to plain RAG instead of losing the ticket."""

    def __init__(
        self,
        client: anthropic.Anthropic | None = None,
        *,
        model: str = DEFAULT_MODEL,
        prompt_version: str = REWRITE_PROMPT,
        cache_dir: Path = CACHE_DIR,
    ):
        self.client = client
        self.model = model
        self.prompt = load_prompt("rewrite", prompt_version)
        self.cache_path = cache_dir / "rewrites" / f"{prompt_version}-{model}.json"
        self.cost_usd = 0.0  # spent by this instance (cache hits are free)
        self.failures: list[str] = []
        self._lock = threading.Lock()
        self._cache: dict[str, str] = (
            json.loads(self.cache_path.read_text(encoding="utf-8"))
            if self.cache_path.exists()
            else {}
        )

    def __call__(self, ticket_text: str) -> str:
        key = hashlib.sha1(ticket_text.encode("utf-8")).hexdigest()
        with self._lock:
            if key in self._cache:
                return self._cache[key]
        self.client = self.client or anthropic.Anthropic()
        outcome = structured_call(
            self.client,
            model=self.model,
            system=self.prompt.text,
            user=wrap_ticket(ticket_text),
            wire_schema=_SCHEMA,
            output_model=Rewrite,
            prompt_id=self.prompt.id,
            generation_name="rewrite-query",
            effort=self.prompt.meta.get("effort", "low"),
            max_tokens=400,
        )
        with self._lock:
            if outcome.stats is not None and outcome.stats.cost_usd:
                self.cost_usd += outcome.stats.cost_usd
            if not isinstance(outcome, Parsed) or not outcome.value.query.strip():
                self.failures.append(ticket_text[:60])
                return ticket_text
            self._cache[key] = outcome.value.query.strip()
            self._save()
            return self._cache[key]

    def _save(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.cache_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._cache, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.cache_path)
