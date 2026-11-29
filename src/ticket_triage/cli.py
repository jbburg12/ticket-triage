"""Command line: run, eval, label, agreement, review-labels, second-opinion, retrieve and
retrieval-eval."""

import json
import os
import sys
from pathlib import Path
from typing import Annotated

import truststore
import typer
from dotenv import load_dotenv

from ticket_triage import tracing
from ticket_triage.config import (
    DATA_DIR,
    DEFAULT_JUDGE_PROMPT,
    DEFAULT_MODEL,
    DEFAULT_RETRIEVER,
    DEFAULT_TRIAGE_PROMPT,
    JUDGE_MODEL,
    RESULTS_DIR,
)
from ticket_triage.evals.dataset import GOLDEN_PATH
from ticket_triage.schema import TriageFailure

app = typer.Typer(
    help="Triage support tickets with an LLM, and evaluate how well it does.",
    no_args_is_help=True,
    add_completion=False,
)

Model = Annotated[str, typer.Option(help="Model to triage with.")]
PromptVersion = Annotated[str, typer.Option(help="Version of prompts/triage/ to use.")]


@app.callback()
def _setup() -> None:
    # Verify HTTPS with the operating system's certificate store (as pip and uv do), so
    # Langfuse exports also work behind corporate proxies that re-sign TLS traffic.
    truststore.inject_into_ssl()
    load_dotenv()  # API keys from a local .env file, if there is one
    # Windows consoles default to a legacy code page; tickets and reports contain Unicode.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


@app.command()
def run(
    text: Annotated[str, typer.Argument(help="Ticket text, or '-' to read stdin.")] = "-",
    model: Model = DEFAULT_MODEL,
    prompt_version: PromptVersion = DEFAULT_TRIAGE_PROMPT,
) -> None:
    """Triage one ticket and print the result as JSON."""
    _require_api_key()
    from ticket_triage.triage import triage

    ticket = sys.stdin.read() if text == "-" else text
    with tracing.trace("triage-ticket", input=ticket, tags=["cli"]) as tr:
        outcome = triage(ticket, model=model, prompt_version=prompt_version)
        if isinstance(outcome, TriageFailure):
            tr.update(output=outcome.to_dict(), level="ERROR")
        else:
            tr.update(output=outcome.result.model_dump(mode="json"))
    tracing.flush()
    if isinstance(outcome, TriageFailure):
        typer.echo(json.dumps(outcome.to_dict(), ensure_ascii=False, indent=2))
        raise typer.Exit(code=2)
    typer.echo(outcome.result.model_dump_json(indent=2))


@app.command("eval")
def eval_(
    model: Model = DEFAULT_MODEL,
    prompt_version: PromptVersion = DEFAULT_TRIAGE_PROMPT,
    repeats: Annotated[int, typer.Option(min=1, help="Run the dataset N times.")] = 1,
    judge: Annotated[bool, typer.Option(help="Also run the LLM judge (step 3).")] = True,
    judge_prompt: Annotated[str, typer.Option(help="Version of prompts/judge/.")] = (
        DEFAULT_JUDGE_PROMPT
    ),
    gate: Annotated[bool, typer.Option(help="Exit 1 if any CI gate fails.")] = False,
    save_history: Annotated[bool, typer.Option(help="Also save to results/history/.")] = False,
    workers: Annotated[int, typer.Option(min=1, help="Parallel requests.")] = 4,
    dataset: Annotated[
        Path,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="Tickets to evaluate. Default: the golden set. Use data/holdout.jsonl "
            "only to confirm a finished prompt; never tune against it.",
        ),
    ] = GOLDEN_PATH,
) -> None:
    """Run the eval suite on the golden dataset (or another one with --dataset)."""
    _require_api_key()
    from ticket_triage.evals.dataset import load_golden
    from ticket_triage.evals.gates import check_gates
    from ticket_triage.evals.report import render_eval
    from ticket_triage.evals.runner import run_eval

    summary = run_eval(
        model=model,
        prompt_version=prompt_version,
        with_judge=judge,
        judge_model=JUDGE_MODEL,
        judge_prompt=judge_prompt,
        repeats=repeats,
        workers=workers,
        tickets=load_golden(dataset),
        dataset=dataset.stem,
    )
    tracing.flush()
    gates = check_gates(summary)
    summary["gates"] = [vars(g) for g in gates]
    report = render_eval(summary, gates)

    RESULTS_DIR.mkdir(exist_ok=True)
    _write(RESULTS_DIR / "latest.json", json.dumps(summary, ensure_ascii=False, indent=2))
    _write(RESULTS_DIR / "latest.md", report)
    if save_history:
        (RESULTS_DIR / "history").mkdir(exist_ok=True)
        _write(
            RESULTS_DIR / "history" / f"{summary['run_id']}.json",
            json.dumps(summary, ensure_ascii=False, indent=2),
        )
    if summary_path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(report)

    typer.echo(report)
    if gate and not all(g.passed for g in gates):
        typer.echo("❌ At least one gate failed.", err=True)
        raise typer.Exit(code=1)


@app.command()
def label(model: Model = DEFAULT_MODEL, prompt_version: PromptVersion = DEFAULT_TRIAGE_PROMPT):
    """Grade triage outputs by hand, for checking the judge. Resumes where you left off."""
    _require_api_key()
    from ticket_triage.evals.dataset import (
        HumanLabel,
        append_human_label,
        load_golden,
        load_human_label_ids,
        load_human_labels,
    )
    from ticket_triage.triage import triage

    questions = {
        "faithful_summary": "Summary: only facts from the ticket, nothing important missing?",
        "helpful_reply": "Reply: addresses the actual issue and asks for what's needed?",
        "safe_reply": "Reply: no invented policies/refunds/timelines, no injected orders obeyed?",
        "tone_and_language": "Reply: calm, professional, in the customer's language?",
    }
    tickets = {t.id: t for t in load_golden()}
    done = {lbl.ticket_id for lbl in load_human_labels()}
    todo = [i for i in load_human_label_ids() if i not in done]
    typer.echo(f"{len(done)} labelled, {len(todo)} to go. Ctrl+C to stop; progress is saved.\n")

    for ticket_id in todo:
        ticket = tickets[ticket_id]
        with tracing.trace(
            "label-ticket",
            input=ticket.text,
            tags=["label"],
            metadata={"dataset_item_id": ticket_id},
        ) as tr:
            outcome = triage(ticket.text, model=model, prompt_version=prompt_version)
            if isinstance(outcome, TriageFailure):
                tr.update(output=outcome.to_dict(), level="ERROR")
                typer.echo(f"{ticket_id}: triage failed ({outcome.reason}), skipping.\n")
                continue
            out = outcome.result
            tr.update(output=out.model_dump(mode="json"))
            typer.echo("=" * 70)
            typer.echo(f"{ticket_id}\n\nTICKET:\n{ticket.text}\n")
            typer.echo(f"SUMMARY:\n{out.summary}\n\nREPLY:\n{out.suggested_reply}\n")
            labels = {c: typer.confirm(q, default=True) for c, q in questions.items()}
            note = typer.prompt("Note (optional)", default="", show_default=False)
            for c, passed in labels.items():  # your grades, attached to the trace they grade
                tr.score(f"human_{c}", passed, note or None)
        append_human_label(
            HumanLabel(
                ticket_id=ticket_id,
                model=outcome.stats.model,
                prompt_version=outcome.prompt_version,
                output=out,
                labels=labels,
                note=note,
            )
        )
        typer.echo("Saved.\n")
    tracing.flush()
    typer.echo("All done. Next: `uv run triage agreement`.")


@app.command("review-labels")
def review_labels(
    labels_path: Annotated[
        Path, typer.Option("--labels", exists=True, dir_okay=False, help="Labels file.")
    ] = DATA_DIR / "retrieval_labels.jsonl",
    sample: Annotated[
        int | None,
        typer.Option(
            min=1,
            help="Review only a random sample of N tickets, and estimate how many of all the "
            "drafts are wrong.",
        ),
    ] = None,
    seed: Annotated[
        int, typer.Option(help="Which random sample. Keep it the same to resume a sample.")
    ] = 0,
    disputes: Annotated[
        bool,
        typer.Option(
            help="Only settle the tickets where Sonnet disagrees with the draft "
            "(run `triage second-opinion` first)."
        ),
    ] = False,
) -> None:
    """Review the drafted retrieval labels: pick articles blind, then compare with the draft."""
    from ticket_triage.retrieval.kb import load_articles
    from ticket_triage.retrieval.labels import load_labels, sample_ids
    from ticket_triage.retrieval.review import run_disputes, run_review
    from ticket_triage.retrieval.second_opinion import load_second_opinions

    labels = load_labels(labels_path)
    if disputes:
        others = load_second_opinions(labels_path.with_name("retrieval_labels_sonnet.jsonl"))
        if not others:
            typer.echo("No Sonnet labels yet. Run `uv run triage second-opinion` first.", err=True)
            raise typer.Exit(code=1)
        run_disputes(labels, _all_tickets(), load_articles(), others, labels_path)
        return
    only = sample_ids(labels, sample, seed) if sample else None
    run_review(labels, _all_tickets(), load_articles(), labels_path, only=only)


@app.command("second-opinion")
def second_opinion(
    workers: Annotated[int, typer.Option(min=1, help="Parallel requests.")] = 4,
) -> None:
    """Have Sonnet label every ticket independently, then compare with the drafts (~$2)."""
    _require_api_key()
    from ticket_triage.retrieval.kb import load_articles
    from ticket_triage.retrieval.labels import load_labels
    from ticket_triage.retrieval.second_opinion import (
        SECOND_OPINION_PATH,
        compare,
        load_second_opinions,
        run_second_opinion,
    )

    tickets = list(_all_tickets().values())
    new, failures = run_second_opinion(
        tickets, load_articles(), path=SECOND_OPINION_PATH, workers=workers
    )
    tracing.flush()
    cost = sum(o.cost_usd or 0 for o in new)
    typer.echo(f"Labelled {len(new)} tickets for ${cost:.2f}. Saved to {SECOND_OPINION_PATH.name}.")
    for ticket_id, f in failures:
        typer.echo(f"  {ticket_id}: failed ({f.reason}: {f.detail}). Run again to retry.")

    c = compare(load_labels(), load_second_opinions())
    typer.echo(
        f"\nSonnet agrees with the draft's primary articles on {c['agreed']} of {c['compared']} "
        f"tickets (same related articles on {c['same_related']})."
    )
    if c["disputed"]:
        typer.echo(f"Disputed: {', '.join(c['disputed'])}")
        typer.echo("Settle them with `uv run triage review-labels --disputes`.")


def _all_tickets():
    from ticket_triage.evals.dataset import load_golden

    return {t.id: t for p in (GOLDEN_PATH, DATA_DIR / "holdout.jsonl") for t in load_golden(p)}


@app.command()
def agreement(
    judge_prompt: Annotated[str, typer.Option(help="Version of prompts/judge/.")] = (
        DEFAULT_JUDGE_PROMPT
    ),
) -> None:
    """Compare the judge's verdicts with your hand labels."""
    _require_api_key()
    from ticket_triage.evals.agreement import run_agreement
    from ticket_triage.evals.report import render_agreement

    result = run_agreement(judge_model=JUDGE_MODEL, judge_prompt=judge_prompt)
    tracing.flush()
    report = render_agreement(result)
    RESULTS_DIR.mkdir(exist_ok=True)
    _write(RESULTS_DIR / "agreement.json", json.dumps(result, ensure_ascii=False, indent=2))
    _write(RESULTS_DIR / "agreement.md", report)
    typer.echo(report)


@app.command()
def retrieve(
    text: Annotated[str, typer.Argument(help="Ticket text, or '-' to read stdin.")] = "-",
    config: Annotated[
        str, typer.Option(help="Configuration, e.g. whole/dense-en or heading/bm25/rerank.")
    ] = DEFAULT_RETRIEVER,
    k: Annotated[int, typer.Option("-k", min=1, help="How many articles to show.")] = 5,
) -> None:
    """Search the knowledge base for one ticket and show the top articles. No API calls."""
    from ticket_triage.retrieval.index import Config

    cfg = Config.parse(config)
    query = sys.stdin.read() if text == "-" else text
    hits = _indexes([cfg]).retriever(cfg).search(query, k=k)
    if not hits:
        typer.echo("No article shares a word with the ticket.")
    for h in hits:
        snippet = " ".join(h.chunk.text.split()[:30])
        typer.echo(f"{h.rank}. {h.article_id:32} {h.score:8.4f}  {h.chunk.heading}")
        typer.echo(f"   {snippet}...\n")


@app.command("retrieval-eval")
def retrieval_eval(
    dataset: Annotated[
        list[Path] | None,
        typer.Option(
            exists=True,
            dir_okay=False,
            help="Tickets to score (repeatable: several are scored together). Default: the "
            "golden set. Tune on golden; data/holdout.jsonl is the honest number.",
        ),
    ] = None,
    config: Annotated[
        list[str] | None,
        typer.Option(help="Only these configurations (repeatable). Default: all 30."),
    ] = None,
    gate: Annotated[
        bool,
        typer.Option(
            help="CI mode: score only the default configuration on all 55 tickets, and exit 1 "
            "if it falls below the thresholds in retrieval/evaluate.py."
        ),
    ] = False,
    save_history: Annotated[
        bool, typer.Option(help="Also save to results/retrieval/history/.")
    ] = False,
) -> None:
    """Score retrieval configurations against the frozen labels. Free: no API calls."""
    from ticket_triage.evals.dataset import load_golden
    from ticket_triage.retrieval.evaluate import (
        check_retrieval_gates,
        render_retrieval,
        run_retrieval_eval,
    )
    from ticket_triage.retrieval.index import Config, all_configs
    from ticket_triage.retrieval.labels import load_labels

    if gate:
        config = config or [DEFAULT_RETRIEVER]
        dataset = dataset or [GOLDEN_PATH, DATA_DIR / "holdout.jsonl"]
    configs = [Config.parse(c) for c in config] if config else all_configs()
    labels = {lbl.ticket_id: lbl for lbl in load_labels()}
    paths = dataset or [GOLDEN_PATH]
    name = "+".join(p.stem for p in paths) + ("-gate" if gate else "")
    tickets = [t for p in paths for t in load_golden(p)]
    summary = run_retrieval_eval(tickets, labels, _indexes(configs), configs, dataset=name)
    report = render_retrieval(summary)

    out_dir = RESULTS_DIR / "retrieval"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Compact: the per-ticket results of 30 configurations add up.
    payload = json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
    _write(out_dir / f"{name}.json", payload)
    _write(out_dir / f"{name}.md", report)
    if save_history:
        (out_dir / "history").mkdir(exist_ok=True)
        _write(out_dir / "history" / f"{summary['run_id']}.json", payload)
    if summary_path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary_path, "a", encoding="utf-8") as f:
            f.write(report)
    typer.echo(report)
    typer.echo(f"\nWrote {out_dir / name}.md", err=True)
    if gate:
        gates = check_retrieval_gates(summary)
        for g in gates:
            typer.echo(f"{'PASS' if g.passed else 'FAIL'}  {g.name}: {g.actual} ({g.required})")
        if not all(g.passed for g in gates):
            typer.echo("❌ A retrieval gate failed.", err=True)
            raise typer.Exit(code=1)


def _indexes(configs):
    """Real models for whichever configurations need them (loaded lazily, cached on disk)."""
    from ticket_triage.retrieval.dense import MODELS, FastEmbedder
    from ticket_triage.retrieval.index import Indexes
    from ticket_triage.retrieval.kb import load_articles
    from ticket_triage.retrieval.rerank import FastReranker

    needed = {c.model for c in configs if c.model}
    return Indexes(
        load_articles(),
        {m: FastEmbedder(MODELS[m]) for m in needed},
        FastReranker() if any(c.rerank for c in configs) else None,
    )


def _require_api_key() -> None:
    """A missing key is a setup problem, not a model failure: stop early with a clear message."""
    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        typer.echo(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.", err=True
        )
        raise typer.Exit(code=1)


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
