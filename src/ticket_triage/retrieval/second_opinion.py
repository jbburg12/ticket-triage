"""A second, independent set of retrieval labels from Sonnet, and the comparison with the drafts.

Claude (in Claude Code) drafted data/retrieval_labels.jsonl. Sonnet labels the same tickets
without seeing those drafts. Where the two agree on the primary articles, the label is
accepted; where they disagree, a human settles it with `triage review-labels --disputes`,
reading only the articles in dispute (SPEC-retrieval.md §5).

Both labellers are Claude models, so they can share blind spots: agreement is evidence a
label is right, not proof.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic
from pydantic import BaseModel, ConfigDict

from ticket_triage.config import DATA_DIR, JUDGE_MODEL
from ticket_triage.evals.dataset import GoldenTicket, read_jsonl
from ticket_triage.llm import structured_call
from ticket_triage.prompts import load_prompt
from ticket_triage.retrieval.kb import Article
from ticket_triage.retrieval.labels import RetrievalLabel
from ticket_triage.schema import TriageFailure
from ticket_triage.triage import wrap_ticket

SECOND_OPINION_PATH = DATA_DIR / "retrieval_labels_sonnet.jsonl"
LABEL_PROMPT = "v1"


class LabelOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str
    primary: list[str]
    related: list[str]


class SecondOpinion(BaseModel):
    """One line of retrieval_labels_sonnet.jsonl."""

    model_config = ConfigDict(extra="forbid")

    ticket_id: str
    primary: list[str]
    related: list[str]
    reason: str
    model: str
    prompt: str
    cost_usd: float | None = None


def wire_schema(article_ids: list[str]) -> dict:
    """The output format. Listing the ids as an enum means Sonnet can't invent an article."""
    ids = {"type": "array", "items": {"type": "string", "enum": article_ids}}
    return {
        "type": "object",
        # "reason" first, so the model explains before it picks.
        "properties": {"reason": {"type": "string"}, "primary": ids, "related": ids},
        "required": ["reason", "primary", "related"],
        "additionalProperties": False,
    }


def render_kb(articles: dict[str, Article]) -> str:
    parts = [
        f'<article id="{a.id}" section="{a.section}" plans="{a.plans}">\n'
        f"# {a.title}\n\n{a.body}\n</article>"
        for a in articles.values()
    ]
    return "<knowledge_base>\n" + "\n\n".join(parts) + "\n</knowledge_base>"


def label_ticket(
    ticket: GoldenTicket,
    articles: dict[str, Article],
    *,
    client: anthropic.Anthropic,
    model: str = JUDGE_MODEL,
    prompt_version: str = LABEL_PROMPT,
) -> SecondOpinion | TriageFailure:
    prompt = load_prompt("retrieval_label", prompt_version)
    outcome = structured_call(
        client,
        model=model,
        system=prompt.text,
        user=f"{render_kb(articles)}\n\n{wrap_ticket(ticket.text)}",
        wire_schema=wire_schema(list(articles)),
        output_model=LabelOutput,
        prompt_id=prompt.id,
        generation_name="label-retrieval",
        effort=prompt.meta.get("effort", "medium"),
    )
    if isinstance(outcome, TriageFailure):
        return outcome
    out = outcome.value
    primary = list(dict.fromkeys(out.primary))
    return SecondOpinion(
        ticket_id=ticket.id,
        primary=primary,
        related=[r for r in dict.fromkeys(out.related) if r not in primary],
        reason=out.reason,
        model=outcome.stats.model,
        prompt=prompt.id,
        cost_usd=outcome.stats.cost_usd,
    )


def load_second_opinions(path: Path = SECOND_OPINION_PATH) -> dict[str, SecondOpinion]:
    return {row["ticket_id"]: SecondOpinion.model_validate(row) for row in read_jsonl(path)}


def run_second_opinion(
    tickets: list[GoldenTicket],
    articles: dict[str, Article],
    *,
    path: Path = SECOND_OPINION_PATH,
    workers: int = 4,
    client: anthropic.Anthropic | None = None,
) -> tuple[list[SecondOpinion], list[tuple[str, TriageFailure]]]:
    """Label every ticket not already in `path`, appending as each finishes. Resumable."""
    client = client or anthropic.Anthropic()
    done = load_second_opinions(path)
    todo = [t for t in tickets if t.id not in done]
    new, failures = [], []
    with ThreadPoolExecutor(max_workers=workers) as pool, path.open("a", encoding="utf-8") as f:
        for ticket, result in zip(
            todo, pool.map(lambda t: label_ticket(t, articles, client=client), todo), strict=True
        ):
            if isinstance(result, TriageFailure):
                failures.append((ticket.id, result))
                continue
            f.write(result.model_dump_json() + "\n")
            f.flush()
            new.append(result)
    return new, failures


def agrees(draft: RetrievalLabel, other: SecondOpinion) -> bool:
    """Agreement means the same primary articles. Related only earns partial credit, so a
    difference there isn't worth a human's time."""
    return set(draft.primary) == set(other.primary)


def compare(labels: list[RetrievalLabel], others: dict[str, SecondOpinion]) -> dict:
    both = [lbl for lbl in labels if lbl.ticket_id in others]
    disputed = [lbl.ticket_id for lbl in both if not agrees(lbl, others[lbl.ticket_id])]
    same_related = sum(set(lbl.related) == set(others[lbl.ticket_id].related) for lbl in both)
    return {
        "compared": len(both),
        "agreed": len(both) - len(disputed),
        "disputed": disputed,
        "same_related": same_related,
        "missing": [lbl.ticket_id for lbl in labels if lbl.ticket_id not in others],
    }


def mark_agreed(labels: list[RetrievalLabel], others: dict[str, SecondOpinion]) -> int:
    """Mark unreviewed labels that Sonnet agrees with. Returns how many were newly marked."""
    n = 0
    for i, lbl in enumerate(labels):
        other = others.get(lbl.ticket_id)
        if lbl.reviewed or lbl.checked_by or other is None or not agrees(lbl, other):
            continue
        labels[i] = lbl.model_copy(update={"checked_by": "sonnet-agreed"})
        n += 1
    return n
