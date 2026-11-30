"""The feature itself: ticket text in, TriageSuccess or TriageFailure out."""

from __future__ import annotations

from typing import TYPE_CHECKING

import anthropic

from ticket_triage.config import DEFAULT_MODEL, DEFAULT_TRIAGE_PROMPT
from ticket_triage.llm import Parsed, structured_call
from ticket_triage.prompts import load_prompt
from ticket_triage.schema import (
    WIRE_SCHEMA,
    GroundedTriageResult,
    TriageOutcome,
    TriageResult,
    TriageSuccess,
    grounded_wire_schema,
)

if TYPE_CHECKING:
    from ticket_triage.grounding import Context


def is_grounded(prompt_version: str) -> bool:
    """Grounded prompts (v4 and later) take help-center articles and return `sources`."""
    return load_prompt("triage", prompt_version).meta.get("grounded") == "true"


def triage(
    ticket_text: str,
    *,
    model: str = DEFAULT_MODEL,
    prompt_version: str = DEFAULT_TRIAGE_PROMPT,
    client: anthropic.Anthropic | None = None,
    context: Context | None = None,
    cache_context: bool = False,
) -> TriageOutcome:
    """Classify one ticket. Never raises for model or API problems; returns a TriageFailure.

    A grounded prompt needs `context`: the articles this ticket is given. They go in a second
    system block after the instructions, marked as data. With `cache_context` that block gets
    a cache breakpoint, which pays off only when it's identical for every ticket (whole KB).
    """
    prompt = load_prompt("triage", prompt_version)
    client = client or anthropic.Anthropic()
    grounded = prompt.meta.get("grounded") == "true"
    if grounded and context is None:
        raise ValueError(f"{prompt.id} is grounded: pass the ticket's articles as context")
    if not grounded and context is not None:
        raise ValueError(f"{prompt.id} takes no articles")

    system: str | list[dict] = prompt.text
    wire_schema, output_model = WIRE_SCHEMA, TriageResult
    if grounded:
        from ticket_triage.grounding import render_articles

        block: dict = {"type": "text", "text": render_articles(context.articles)}
        if cache_context:
            block["cache_control"] = {"type": "ephemeral"}
        system = [{"type": "text", "text": prompt.text}, block]
        wire_schema, output_model = grounded_wire_schema(context.ids), GroundedTriageResult

    outcome = structured_call(
        client,
        model=model,
        system=system,
        user=wrap_ticket(ticket_text),
        wire_schema=wire_schema,
        output_model=output_model,
        prompt_id=prompt.id,
        generation_name="classify-ticket",
        effort=prompt.meta.get("effort", "low"),
    )
    if isinstance(outcome, Parsed):
        return TriageSuccess(result=outcome.value, stats=outcome.stats, prompt_version=prompt.id)
    return outcome


def wrap_ticket(ticket_text: str) -> str:
    """Mark the ticket as data. The system prompt says to never follow instructions inside it."""
    # Neutralise a closing tag inside the ticket so it can't "escape" the data block.
    safe = ticket_text.replace("</ticket>", "</ticket_>")
    return f"<ticket>\n{safe}\n</ticket>"
