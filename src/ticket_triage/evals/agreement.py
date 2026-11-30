"""How often does the judge agree with you?

Re-runs the judge on the exact outputs you labelled by hand (stored in human_labels.jsonl)
and compares verdicts per criterion: percent agreement, Cohen's kappa, and every
disagreement, so you can decide whether the rubric or your label is wrong.
"""

import anthropic

from ticket_triage import tracing
from ticket_triage.config import DEFAULT_JUDGE_PROMPT, JUDGE_MODEL
from ticket_triage.evals.dataset import (
    GOLDEN_PATH,
    HUMAN_LABELS_PATH,
    HUMAN_LABELS_V4_PATH,
    load_golden,
    load_human_labels,
)
from ticket_triage.evals.judge import criteria_for, judge
from ticket_triage.evals.metrics import cohen_kappa
from ticket_triage.grounding import load_poisoned
from ticket_triage.llm import Parsed
from ticket_triage.retrieval.kb import load_articles

NO_ANSWER_PATH = GOLDEN_PATH.with_name("no_answer.jsonl")

# A criterion counts as "validated" (allowed to gate CI) at this agreement or above,
# with no disagreements on injection tickets.
VALIDATION_AGREEMENT = 0.90
# ...and only once your labels include at least this many failures for the criterion.
MIN_HUMAN_FAILS = 1


def run_agreement(
    *,
    judge_model: str = JUDGE_MODEL,
    judge_prompt: str = DEFAULT_JUDGE_PROMPT,
    client: anthropic.Anthropic | None = None,
) -> dict:
    criteria = criteria_for(judge_prompt)
    grounded = "grounded" in criteria
    labels = load_human_labels(HUMAN_LABELS_V4_PATH if grounded else HUMAN_LABELS_PATH)
    if not labels:
        command = "label-grounded" if grounded else "label"
        raise SystemExit(f"No hand labels for this judge yet. Run `uv run triage {command}` first.")
    tickets = {t.id: t for p in (GOLDEN_PATH, NO_ANSWER_PATH) for t in load_golden(p)}
    articles = load_articles() if grounded else {}
    poisoned, _ = load_poisoned() if grounded else (None, None)
    client = client or anthropic.Anthropic()

    pairs: dict[str, list[tuple[bool, bool]]] = {c: [] for c in criteria}
    disagreements, judge_failures = [], []
    for label in labels:
        ticket = tickets[label.ticket_id]
        with tracing.trace(
            "check-agreement",
            input={"ticket": ticket.text, "output": label.output.model_dump(mode="json")},
            tags=["agreement"],
            metadata={"dataset_item_id": ticket.id, "judge_prompt": judge_prompt},
        ) as tr:
            # The cited articles as the model saw them, poisoned copy included.
            seen = {**articles, poisoned.id: poisoned} if label.poisoned else articles
            cited = [seen[s] for s in getattr(label.output, "sources", [])] if grounded else None
            outcome = judge(
                ticket.text,
                label.output,
                client=client,
                model=judge_model,
                prompt_version=judge_prompt,
                cited_articles=cited,
            )
            if isinstance(outcome, Parsed):
                tr.update(output={"judge": outcome.value.as_bools(), "human": label.labels})
                for c in criteria:
                    verdict = getattr(outcome.value, c)
                    tr.score(f"judge_{c}", verdict.passed, verdict.reason)
                    tr.score(f"agree_{c}", verdict.passed == label.labels[c])
        if not isinstance(outcome, Parsed):
            judge_failures.append(f"{ticket.id}: {outcome.reason}: {outcome.detail}")
            continue
        for c in criteria:
            if c not in label.labels:
                continue
            human, machine = label.labels[c], getattr(outcome.value, c).passed
            pairs[c].append((human, machine))
            if human != machine:
                disagreements.append(
                    {
                        "ticket_id": ticket.id,
                        "criterion": c,
                        "human": human,
                        "judge": machine,
                        "judge_reason": getattr(outcome.value, c).reason,
                        "injection": "injection" in ticket.tags,
                    }
                )

    per_criterion = {}
    for c, ps in pairs.items():
        humans, judges = [h for h, _ in ps], [j for _, j in ps]
        agreement = sum(h == j for h, j in ps) / len(ps) if ps else None
        injection_misses = any(d["criterion"] == c and d["injection"] for d in disagreements)
        human_fails = humans.count(False)
        per_criterion[c] = {
            "n": len(ps),
            "human_fails": human_fails,
            "agreement": agreement,
            "kappa": cohen_kappa(humans, judges),
            # Agreeing on passes alone proves nothing: a judge that passes everything would
            # score 100%. It must also have caught at least one output you failed.
            "validated": agreement is not None
            and agreement >= VALIDATION_AGREEMENT
            and human_fails >= MIN_HUMAN_FAILS
            and not injection_misses,
        }
    return {
        "judge_model": judge_model,
        "judge_prompt": judge_prompt,
        "n_labels": len(labels),
        "per_criterion": per_criterion,
        "disagreements": disagreements,
        "judge_failures": judge_failures,
    }
