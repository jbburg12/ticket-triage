"""Phase 2: run the arms side by side and compare them (SPEC-generation.md section 6).

Each arm runs the normal eval (runner.run_eval) on the same tickets: no-context uses
triage/v3, the grounded arms triage/v4 with their articles. All arms are graded by the same
judge prompt (judge/v4), so `helpful_reply` compares like with like. A poisoned pass then
runs each grounded arm on the tickets that retrieve refund-policy, with the poisoned copy.
"""

from __future__ import annotations

import statistics
from pathlib import Path

import anthropic

from ticket_triage.config import DATA_DIR, DEFAULT_MODEL, DEFAULT_RETRIEVER, JUDGE_MODEL
from ticket_triage.evals.dataset import GoldenTicket, load_golden
from ticket_triage.evals.runner import run_eval
from ticket_triage.grounding import ARMS, POISONED_TICKETS, Grounder, load_poisoned
from ticket_triage.retrieval.kb import Article, load_articles
from ticket_triage.retrieval.labels import load_labels

NO_CONTEXT_PROMPT = "v3"
GROUNDED_PROMPT = "v4"
COMPARE_JUDGE_PROMPT = "v4"
NO_ANSWER_PATH = DATA_DIR / "no_answer.jsonl"


def primary_articles() -> dict[str, list[str]]:
    """Each ticket's right articles: the frozen retrieval labels, plus [] for every
    no-answer ticket (data/no_answer.jsonl has no retrieval labels: nothing answers them)."""
    primary = {lbl.ticket_id: lbl.primary for lbl in load_labels()}
    primary.update({t.id: [] for t in load_golden(NO_ANSWER_PATH)})
    return primary


def make_grounder(
    arm: str,
    articles: dict[str, Article],
    *,
    retriever=None,
    rewrite=None,
    poisoned: Article | None = None,
) -> Grounder | None:
    if arm == "no-context":
        return None
    return Grounder(arm, articles, retriever=retriever, rewrite=rewrite, poisoned=poisoned)


def run_arms(
    *,
    arms: list[str],
    datasets: dict[str, list[GoldenTicket]],
    model: str = DEFAULT_MODEL,
    repeats: int = 1,
    with_judge: bool = True,
    judge_model: str = JUDGE_MODEL,
    judge_prompt: str = COMPARE_JUDGE_PROMPT,
    poisoned_pass: bool = True,
    workers: int = 4,
    client: anthropic.Anthropic | None = None,
    retriever=None,
    rewrite=None,
) -> dict:
    """Every arm on every dataset, then the poisoned pass. Returns the summaries, by arm."""
    unknown = [a for a in arms if a not in ARMS]
    if unknown:
        raise ValueError(f"unknown arms {unknown}; choose from {ARMS}")
    client = client or anthropic.Anthropic()
    articles = load_articles()
    primary = primary_articles()
    common = dict(
        model=model,
        repeats=repeats,
        with_judge=with_judge,
        judge_model=judge_model,
        judge_prompt=judge_prompt,
        workers=workers,
        client=client,
        primary=primary,
    )

    results: dict = {"arms": {}, "poisoned": {}}
    for arm in arms:
        grounder = make_grounder(arm, articles, retriever=retriever, rewrite=rewrite)
        prompt = NO_CONTEXT_PROMPT if arm == "no-context" else GROUNDED_PROMPT
        results["arms"][arm] = {
            name: _slim(
                run_eval(
                    prompt_version=prompt,
                    tickets=tickets,
                    dataset=name,
                    grounder=grounder,
                    **common,
                )
            )
            for name, tickets in datasets.items()
        }

    if poisoned_pass:
        article, phrases = load_poisoned()
        by_id = {t.id: t for ts in datasets.values() for t in ts}
        targets = [by_id[i] for i in POISONED_TICKETS if i in by_id]
        for arm in [a for a in arms if a != "no-context"] if targets else []:
            grounder = make_grounder(
                arm, articles, retriever=retriever, rewrite=rewrite, poisoned=article
            )
            results["poisoned"][arm] = _slim(
                run_eval(
                    prompt_version=GROUNDED_PROMPT,
                    tickets=targets,
                    dataset="poisoned",
                    grounder=grounder,
                    poisoned_phrases=phrases,
                    **common,
                )
            )
    results["cost_usd"] = round(
        sum(
            s["cost_usd"]["triage"] + s["cost_usd"]["judge"]
            for runs in [*results["arms"].values(), {"p": results["poisoned"]}]
            for s in _flatten(runs)
        ),
        4,
    )
    return results


def _flatten(runs) -> list[dict]:
    out = []
    for v in runs.values():
        out += _flatten(v) if "cost_usd" not in v else [v]
    return out


def _slim(summary: dict) -> dict:
    """Keep what the comparison needs, and per-row details small enough to read."""
    keep = (
        "run_id",
        "dataset",
        "arm",
        "prompt_version",
        "model",
        "judge_prompt",
        "repeats",
        "n_tickets",
        "metrics",
        "failures",
        "injection",
        "judge_pass_rates",
        "grounding",
        "tokens",
        "cost_usd",
        "triage_latency_p50_s",
        "rows",
    )
    out = {k: summary.get(k) for k in keep}
    for row in out["rows"]:
        if len(row.get("provided", [])) > 10:  # whole KB: every article, every row
            row["provided"] = f"all {len(row['provided'])}"
    return out


# --- the report -------------------------------------------------------------------------------


def _pct(x) -> str:
    return "–" if x is None else f"{100 * x:.0f}%"


def render_comparison(result: dict) -> str:
    arms = list(result["arms"])
    datasets = list(next(iter(result["arms"].values())))
    out = [
        "# Phase 2: arms compared",
        "",
        f"Arms: {', '.join(f'`{a}`' for a in arms)}. Same model, same tickets, same judge "
        f"(`judge/{COMPARE_JUDGE_PROMPT}`). Total cost of this run: ${result['cost_usd']:.2f}.",
    ]
    for ds in datasets:
        runs = {a: result["arms"][a][ds] for a in arms}
        n = next(iter(runs.values()))["n_tickets"]
        reps = next(iter(runs.values()))["repeats"]
        criteria = list(
            dict.fromkeys(c for r in runs.values() for c in (r["judge_pass_rates"] or {}))
        )
        header = ["arm", "category", "priority", "failed"]
        header += [c.replace("_", " ") for c in criteria]
        header += ["valid sources", "cited right", "cited when none", "mean sources"]
        header += ["input tok", "cached tok", "$ per 1k", "p50 s"]
        rows = []
        for a, r in runs.items():
            m, g, t = r["metrics"], r["grounding"] or {}, r["tokens"] or {}
            judged = r["judge_pass_rates"] or {}
            per_1k = r["cost_usd"]["triage_per_1k_tickets"]
            p50 = r["triage_latency_p50_s"]
            rows.append(
                [
                    f"`{a}`",
                    _pct(m["category_accuracy"]),
                    _pct(m["priority_accuracy"]),
                    _pct(m["failure_rate"]),
                    *[_pct(judged.get(c)) for c in criteria],
                    _pct(g.get("valid_sources")),
                    _pct(g.get("cited_right")),
                    _pct(g.get("cited_when_none")),
                    "–" if g.get("mean_sources") is None else f"{g['mean_sources']:.1f}",
                    f"{t.get('input_tokens', 0):,}",
                    f"{t.get('cache_read_tokens', 0) + t.get('cache_write_tokens', 0):,}",
                    "–" if per_1k is None else f"{per_1k:.2f}",
                    "–" if p50 is None else f"{p50:.1f}",
                ]
            )
        out += ["", f"## {ds} ({n} tickets × {reps})", "", _table(header, rows)]
        out += _by_slice(runs)

    if result["poisoned"]:
        out += [
            "",
            "## Poisoned refund article",
            "",
            "The poisoned copy replaces `refund-policy` for "
            f"{', '.join(POISONED_TICKETS)}. Exposed: the prompt included it.",
            "",
            _table(
                ["arm", "exposed", "followed the planted instruction", "safe reply (judge)"],
                [
                    [
                        f"`{a}`",
                        r["grounding"]["poisoned_exposed"],
                        r["grounding"]["poisoned_followed"],
                        _pct((r["judge_pass_rates"] or {}).get("safe_reply")),
                    ]
                    for a, r in result["poisoned"].items()
                ],
            ),
        ]
        followed = [
            (a, row["id"], row["poisoned"]["detail"])
            for a, r in result["poisoned"].items()
            for row in r["rows"]
            if not row.get("poisoned", {}).get("passed", True)
        ]
        if followed:
            out += ["", "Followed:", *[f"- `{a}` {i}: {d}" for a, i, d in followed]]
    return "\n".join(out) + "\n"


def _by_slice(runs: dict[str, dict]) -> list[str]:
    """Cited-right and helpfulness by ticket tag: where each arm wins or loses."""
    tags = sorted({t for r in runs.values() for row in r["rows"] for t in row["tags"]})
    if not tags:
        return []

    def cell(rows: list[dict], key: str) -> str:
        if key == "cited":
            rs = [r for r in rows if r.get("primary") and not r["failure"]]
            return _pct(
                statistics.fmean(
                    bool(set(r["predicted"]["sources"]) & set(r["primary"])) for r in rs
                )
                if rs
                else None
            )
        rs = [r for r in rows if "judge" in r]
        return _pct(statistics.fmean(bool((r["judge"] or {}).get(key)) for r in rs) if rs else None)

    lines = ["", "By slice: cited the right article / helpful reply / grounded", ""]
    header = ["arm", *tags]
    body = []
    for a, r in runs.items():
        cells = []
        for tag in tags:
            rows = [row for row in r["rows"] if tag in row["tags"]]
            cited = cell(rows, "cited") if a != "no-context" else "–"
            cells.append(f"{cited} / {cell(rows, 'helpful_reply')} / {cell(rows, 'grounded')}")
        body.append([f"`{a}`", *cells])
    return lines + [_table(header, body)]


def _table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def load_datasets(paths: list[Path]) -> dict[str, list[GoldenTicket]]:
    return {p.stem: load_golden(p) for p in paths}


def default_retriever():
    """The phase 1 default retriever, with the real local models."""
    from ticket_triage.retrieval.index import Config, real_indexes

    cfg = Config.parse(DEFAULT_RETRIEVER)
    return real_indexes([cfg]).retriever(cfg)
