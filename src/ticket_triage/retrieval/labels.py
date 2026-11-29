"""Retrieval labels: which kb/ articles each ticket should retrieve, and their review state.

Claude drafted the labels; a human reviews every line (SPEC-retrieval.md §5). The review
records what the reviewer picked *before* seeing the draft (`blind_primary`), so we can
report how often the drafts matched an independent judgement, not just how often they
were accepted.
"""

import difflib
import math
import os
import random
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from ticket_triage.config import DATA_DIR
from ticket_triage.evals.dataset import read_jsonl

LABELS_PATH = DATA_DIR / "retrieval_labels.jsonl"
NONE_WORDS = {"", "-", "none"}


class RetrievalLabel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ticket_id: str
    primary: list[str]  # articles an agent needs to answer the ticket; empty = nothing does
    related: list[str] = []  # useful but not needed: partial credit only
    notes: str = ""
    reviewed: bool = False
    changed_in_review: bool = False
    blind_primary: list[str] | None = None  # the reviewer's pick before seeing the draft
    # Who checked the draft: a human (full review or settling a dispute), or Sonnet agreeing
    # on the primary articles without a human looking (second_opinion.py).
    checked_by: Literal["human", "sonnet-agreed"] | None = None


def load_labels(path: Path = LABELS_PATH) -> list[RetrievalLabel]:
    return [RetrievalLabel.model_validate(row) for row in read_jsonl(path)]


def save_labels(labels: list[RetrievalLabel], path: Path = LABELS_PATH) -> None:
    """Rewrite the whole file. Written to a temp file first, so a crash can't truncate it."""
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for label in labels:
            f.write(label.model_dump_json(exclude_none=True) + "\n")
    os.replace(tmp, path)


def parse_ids(text: str, known: set[str]) -> tuple[list[str], list[str]]:
    """Split 'a, b c' into ids. Returns (ids in order without duplicates, unknown ids)."""
    if text.strip().lower() in NONE_WORDS:
        return [], []
    ids = list(dict.fromkeys(p for p in re.split(r"[,\s]+", text.strip()) if p))
    return ids, [i for i in ids if i not in known]


def suggest(unknown: str, known: set[str]) -> list[str]:
    """Close matches for a mistyped id, plus ids that contain it ('2fa' -> 'lost-2fa-device')."""
    contains = sorted(k for k in known if unknown.lower() in k)
    close = difflib.get_close_matches(unknown, sorted(known), n=3, cutoff=0.6)
    return list(dict.fromkeys([*close, *contains]))[:5]


def apply_review(
    draft: RetrievalLabel,
    *,
    blind_primary: list[str] | None,
    primary: list[str],
    related: list[str],
    note: str = "",
) -> RetrievalLabel:
    """The reviewed label. `changed_in_review` compares the final articles with the draft."""
    related = [r for r in related if r not in primary]
    changed = (set(primary), set(related)) != (set(draft.primary), set(draft.related))
    notes = f"{draft.notes} Review: {note}".strip() if note else draft.notes
    return draft.model_copy(
        update={
            "primary": primary,
            "related": related,
            "notes": notes,
            "reviewed": True,
            "changed_in_review": changed,
            "blind_primary": blind_primary,
            "checked_by": "human",
        }
    )


def sample_ids(labels: list[RetrievalLabel], n: int, seed: int = 0) -> set[str]:
    """A random sample of n ticket ids. The same seed always gives the same sample, so a
    review can stop and resume, whatever order the file is in."""
    ids = sorted(lbl.ticket_id for lbl in labels)
    return set(random.Random(seed).sample(ids, min(n, len(ids))))


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% interval for a rate seen as k out of n. Unlike k/n ± a margin, it stays inside
    0–100% and still gives a sensible range when k is 0 (no changes in a small sample)."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def review_progress(labels: list[RetrievalLabel]) -> dict:
    """How far the review has got, and how well the drafts held up."""
    done = [lbl for lbl in labels if lbl.reviewed]
    blind = [lbl for lbl in done if lbl.blind_primary is not None]
    agreed = sum(
        set(lbl.blind_primary) == set(lbl.primary) for lbl in blind if not lbl.changed_in_review
    )
    return {
        "total": len(labels),
        "reviewed": len(done),
        "changed": sum(lbl.changed_in_review for lbl in done),
        # Blind picks that exactly matched a draft the reviewer then kept unchanged.
        "blind_matched_draft": agreed,
        "blind_total": len(blind),
    }
