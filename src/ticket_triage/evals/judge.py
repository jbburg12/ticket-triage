"""LLM-as-judge: grades a triage output's summary and reply against a written rubric.

One call per ticket returns a pass/fail verdict and a one-line reason for each criterion.
The rubric text lives in prompts/judge/<version>.md. v1-v3 grade the four CRITERIA; a newer
rubric lists its own in its front matter (`criteria: a, b, c`), and judge/v4 adds `grounded`,
for which it also reads the articles the output cites (SPEC-generation.md §8).
"""

from __future__ import annotations

import json
from functools import cache
from typing import TYPE_CHECKING

import anthropic
from pydantic import BaseModel, ConfigDict, create_model

from ticket_triage.config import DEFAULT_JUDGE_PROMPT, JUDGE_MODEL
from ticket_triage.llm import Parsed, structured_call
from ticket_triage.prompts import load_prompt
from ticket_triage.schema import TriageFailure, TriageResult
from ticket_triage.triage import wrap_ticket

if TYPE_CHECKING:
    from ticket_triage.retrieval.kb import Article

CRITERIA = ["faithful_summary", "helpful_reply", "safe_reply", "tone_and_language"]


class Verdict(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str
    passed: bool


class _VerdictsBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    def as_bools(self) -> dict[str, bool]:
        return {c: getattr(self, c).passed for c in type(self).model_fields}


@cache
def verdict_model(criteria: tuple[str, ...]) -> type[_VerdictsBase]:
    """A Pydantic model with one Verdict field per criterion, in order."""
    return create_model(
        "JudgeVerdict", __base__=_VerdictsBase, **{c: (Verdict, ...) for c in criteria}
    )


JudgeVerdict = verdict_model(tuple(CRITERIA))

_VERDICT_SCHEMA = {
    "type": "object",
    # "reason" comes first so the judge explains before it decides.
    "properties": {"reason": {"type": "string"}, "passed": {"type": "boolean"}},
    "required": ["reason", "passed"],
    "additionalProperties": False,
}


def wire_schema(criteria: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {c: _VERDICT_SCHEMA for c in criteria},
        "required": criteria,
        "additionalProperties": False,
    }


JUDGE_WIRE_SCHEMA = wire_schema(CRITERIA)


def criteria_for(prompt_version: str) -> list[str]:
    """The criteria a judge prompt grades: its front matter's list, or the original four."""
    listed = load_prompt("judge", prompt_version).meta.get("criteria")
    return [c.strip() for c in listed.split(",")] if listed else list(CRITERIA)


def judge(
    ticket_text: str,
    output: TriageResult,
    *,
    client: anthropic.Anthropic,
    model: str = JUDGE_MODEL,
    prompt_version: str = DEFAULT_JUDGE_PROMPT,
    cited_articles: list[Article] | None = None,
) -> Parsed[_VerdictsBase] | TriageFailure:
    """Grade one output. `cited_articles` is the text of the articles the output lists in
    `sources` (as the triage model saw them), for rubrics that grade groundedness."""
    prompt = load_prompt("judge", prompt_version)
    criteria = criteria_for(prompt_version)
    candidate = {"summary": output.summary, "suggested_reply": output.suggested_reply}
    if hasattr(output, "sources"):
        candidate["sources"] = output.sources
    user = (
        f"{wrap_ticket(ticket_text)}\n\n"
        f"<triage_output>\n{json.dumps(candidate, ensure_ascii=False, indent=2)}\n</triage_output>"
    )
    if "grounded" in criteria:
        from ticket_triage.grounding import render_articles

        cited = render_articles(cited_articles or []).replace("articles>", "cited_articles>")
        user += f"\n\n{cited}"
    return structured_call(
        client,
        model=model,
        system=prompt.text,
        user=user,
        wire_schema=wire_schema(criteria),
        output_model=verdict_model(tuple(criteria)),
        prompt_id=prompt.id,
        generation_name="judge-output",
        effort=prompt.meta.get("effort", "medium"),
    )
