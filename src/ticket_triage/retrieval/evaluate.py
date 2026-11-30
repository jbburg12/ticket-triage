"""The retrieval eval: score every configuration against the frozen labels, write a report.

No LLM calls: retrieval is local models and arithmetic, so a run is free and gives the same
numbers every time (SPEC-retrieval.md §7).
"""

import re
import statistics
import time
from datetime import UTC, datetime

from ticket_triage.config import DEFAULT_RETRIEVER
from ticket_triage.evals.dataset import GoldenTicket
from ticket_triage.evals.gates import Gate
from ticket_triage.retrieval.dense import MODELS
from ticket_triage.retrieval.index import Config, Indexes
from ticket_triage.retrieval.labels import RetrievalLabel
from ticket_triage.retrieval.rerank import RERANK_TOP

KS = (1, 3, 5)
DEPTH = 10  # how far down MRR looks: a right article below rank 10 counts as not found
SLICES = ("clear", "ambiguous", "multi_issue", "angry", "non_english", "injection")
# Extra slices for the hypotheses (§10): tickets with exact product terms (H1), and tickets
# that need one of the two long pages (H4).
EXACT_TERMS = re.compile(r"error \d{3}|\bokta\b|\bvat\b|\bcsv\b", re.IGNORECASE)
LONG_PAGES = {"plans-and-pricing", "known-issues"}
# Articles that look alike but answer different problems (§4). A top-1 miss on one of these
# pairs is a "hard negative" miss (H5, H8).
HARD_NEGATIVES = [
    {"authenticator-codes-rejected", "sms-codes-not-arriving"},
    {"reset-password", "sso-login-loop"},
    {"duplicate-unexpected-charges", "how-seats-work"},
    {"export-csv", "importing-data"},
]


def ticket_slices(ticket: GoldenTicket, label: RetrievalLabel) -> list[str]:
    slices = [t for t in ticket.tags if t in SLICES]
    if EXACT_TERMS.search(ticket.text):
        slices.append("exact_terms")
    if LONG_PAGES & set(label.primary):
        slices.append("long_pages")
    return slices


def score_ticket(ranked: list[str], primary: list[str], related: list[str]) -> dict[str, float]:
    """Article-level metrics for one ticket. `ranked` is article ids, best first."""
    out: dict[str, float] = {}
    for k in KS:
        top = set(ranked[:k])
        out[f"hit@{k}"] = float(bool(top & set(primary)))
        out[f"recall@{k}"] = len(top & set(primary)) / len(primary)
    first = next((r for r, a in enumerate(ranked[:DEPTH], start=1) if a in primary), None)
    out["mrr"] = 1 / first if first else 0.0
    out["related@5"] = float(bool(set(ranked[:5]) & set(primary + related)))
    return out


def classify_miss(ranked: list[str], primary: list[str]) -> dict:
    """Why the first result was wrong: the look-alike partner? And where was the right one?"""
    top1 = ranked[0] if ranked else None
    right = next((r for r, a in enumerate(ranked[:DEPTH], start=1) if a in primary), None)
    return {
        "top1": top1,
        "right_rank": right,
        "hard_negative": any({top1, p} in HARD_NEGATIVES for p in primary),
    }


def mean_metrics(rows: list[dict]) -> dict[str, float]:
    if not rows:
        return {}
    return {m: statistics.fmean(r["metrics"][m] for r in rows) for m in rows[0]["metrics"]}


def run_retrieval_eval(
    tickets: list[GoldenTicket],
    labels: dict[str, RetrievalLabel],
    indexes: Indexes,
    configs: list[Config],
    dataset: str = "golden",
    queries: dict[str, str] | None = None,
) -> dict:
    """Score configurations. `queries` replaces a ticket's text as its search query (phase 2's
    rewrite). Tickets without a label have no right article (data/no_answer.jsonl)."""
    started = datetime.now(UTC)
    labels = {t.id: labels.get(t.id) or RetrievalLabel(ticket_id=t.id, primary=[]) for t in tickets}
    query = {t.id: (queries or {}).get(t.id, t.text) for t in tickets}
    build_s = _build_all(indexes, configs, list(query.values()))

    results = []
    for config in configs:
        retriever = indexes.retriever(config)
        rows = []
        for ticket in tickets:
            label = labels[ticket.id]
            hits = retriever.search(query[ticket.id], k=DEPTH)
            ranked = [h.article_id for h in hits]
            row = {
                "ticket_id": ticket.id,
                "slices": ticket_slices(ticket, label),
                "primary": label.primary,
                "top": [
                    {
                        "article_id": h.article_id,
                        "score": round(h.score, 4),
                        "heading": h.chunk.heading,
                    }
                    for h in hits[:5]
                ],
            }
            if label.primary:
                row["metrics"] = score_ticket(ranked, label.primary, label.related)
                if not row["metrics"]["hit@1"]:
                    row["miss"] = classify_miss(ranked, label.primary)
            rows.append(row)
        # Timed in a second pass, once every model output is cached, so each configuration
        # pays only for its own search. Model time is measured separately (_model_ms).
        latencies = []
        for ticket in tickets:
            t0 = time.perf_counter()
            retriever.search(query[ticket.id], k=DEPTH)
            latencies.append(time.perf_counter() - t0)
        scored = [r for r in rows if "metrics" in r]
        results.append(
            {
                "config": config.name,
                "metrics": mean_metrics(scored),
                "by_slice": {
                    s: {"n": len(in_s), **mean_metrics(in_s)}
                    for s in (*SLICES, "exact_terms", "long_pages")
                    if (in_s := [r for r in scored if s in r["slices"]])
                },
                "p50_ms": round(statistics.median(latencies) * 1000, 2),
                "tickets": rows,
            }
        )

    return {
        "run_id": f"{started:%Y%m%dT%H%M%SZ}-{dataset}",
        "dataset": dataset,
        "timestamp": started.isoformat(),
        "n_tickets": len(tickets),
        "n_scored": sum(1 for t in tickets if labels[t.id].primary),
        "no_answer": [t.id for t in tickets if not labels[t.id].primary],
        "labels": _label_provenance([labels[t.id] for t in tickets]),
        "index": _index_stats(indexes, configs, build_s),
        "model_ms": _model_ms(indexes, configs, [t.text for t in tickets]),
        "results": results,
        "no_answer_separation": {
            r["config"]: sep for r in results if (sep := _separation(r["tickets"]))
        },
        "rewritten": bool(queries),
    }


def _separation(rows: list[dict]) -> dict | None:
    """Phase 1's H7: can a top-1 score cutoff tell "no article applies" from the rest?

    The rule "no answer if the best score is below the cutoff" is tried at every cutoff;
    `best_correct` is how many tickets the best one classifies right. Scores are on each
    configuration's own scale, so cutoffs don't carry across configurations.
    """
    top = {r["ticket_id"]: (r["top"][0]["score"] if r["top"] else float("-inf")) for r in rows}
    none = [top[r["ticket_id"]] for r in rows if not r["primary"]]
    some = [top[r["ticket_id"]] for r in rows if r["primary"]]
    if len(none) < 2 or not some:
        return None
    cutoffs = sorted(set(none + some)) + [float("inf")]
    best = max(sum(s < c for s in none) + sum(s >= c for s in some) for c in cutoffs)
    return {
        "n_none": len(none),
        "n_some": len(some),
        "none_median": statistics.median(none),
        "none_max": max(none),
        "some_median": statistics.median(some),
        # Answerable tickets that score at or below the best-scoring no-answer ticket: what a
        # cutoff that catches every no-answer ticket would also throw away.
        "some_below_none_max": sum(s <= max(none) for s in some),
        "best_correct": best,
    }


def _build_all(indexes: Indexes, configs: list[Config], queries: list[str]) -> dict[str, float]:
    """Build every index up front, and embed every query once, so the timings are separate
    from the per-query latency."""
    timings: dict[str, float] = {}
    for chunking in dict.fromkeys(c.chunking for c in configs):
        t0 = time.perf_counter()
        indexes.bm25(chunking)
        timings[f"{chunking}/bm25"] = time.perf_counter() - t0
    for chunking, model in dict.fromkeys((c.chunking, c.model) for c in configs if c.model):
        t0 = time.perf_counter()
        indexes.dense(chunking, model)
        timings[f"{chunking}/{model}"] = time.perf_counter() - t0
    for model in dict.fromkeys(c.model for c in configs if c.model):
        indexes.embedders[model].embed_queries(queries)  # warms the vector cache
    return {k: round(v, 3) for k, v in timings.items()}


def _model_ms(indexes: Indexes, configs: list[Config], queries: list[str]) -> dict[str, float]:
    """What the models add to each query, measured with nothing cached: embedding one
    ticket, and reranking a 20-chunk shortlist for each chunking. Fakes in tests skip it."""
    out: dict[str, float] = {}
    sample = queries[:10]
    for model in dict.fromkeys(c.model for c in configs if c.model):
        embedder = indexes.embedders[model]
        if hasattr(embedder, "uncached_ms"):
            out[f"embed query ({model})"] = embedder.uncached_ms(sample)
    reranker = indexes.reranker
    if reranker is not None and hasattr(reranker, "uncached_ms"):
        for chunking in dict.fromkeys(c.chunking for c in configs if c.rerank):
            passages = [c.text for c in indexes.chunks(chunking)[:RERANK_TOP]]
            out[f"rerank 20 ({chunking})"] = reranker.uncached_ms(sample[:3], passages)
    return out


def _index_stats(indexes: Indexes, configs: list[Config], build_s: dict[str, float]) -> dict:
    stats = {}
    for chunking in dict.fromkeys(c.chunking for c in configs):
        chunks = indexes.chunks(chunking)
        words = [len(c.text.split()) for c in chunks]
        # Roughly how many chunks are longer than each model reads (1.3 tokens per word is
        # an estimate for English; the model's own tokenizer would give the exact count).
        truncated = {m: sum(w * 1.3 > s.max_tokens for w in words) for m, s in MODELS.items()}
        stats[chunking] = {
            "chunks": len(chunks),
            "median_words": int(statistics.median(words)),
            "max_words": max(words),
            "likely_truncated": truncated,
        }
    return {"chunkings": stats, "build_s": build_s}


def _label_provenance(labels: list[RetrievalLabel]) -> dict[str, int]:
    return {
        "sonnet_agreed": sum(lbl.checked_by == "sonnet-agreed" for lbl in labels),
        "human": sum(lbl.checked_by == "human" for lbl in labels),
        "unchecked": sum(lbl.checked_by is None for lbl in labels),
    }


# --- the report -------------------------------------------------------------------------------


def render_retrieval(summary: dict) -> str:
    res = sorted(summary["results"], key=lambda r: (-r["metrics"]["mrr"], -r["metrics"]["hit@1"]))
    best = res[0]
    lp = summary["labels"]
    out = [
        f"# Retrieval eval: {summary['dataset']}",
        "",
        f"Run `{summary['run_id']}`. {summary['n_scored']} tickets scored "
        f"({len(summary['no_answer'])} with no primary article reported separately). "
        f"Labels: {lp['sonnet_agreed']} agreed by two Claude models without human review, "
        f"{lp['human']} checked by a human"
        + (f", {lp['unchecked']} unchecked" if lp["unchecked"] else "")
        + ".",
        "",
        "## All configurations",
        "",
        "Sorted by MRR. Scored by article: each article takes the rank of its best chunk. "
        f"With {summary['n_scored']} tickets, one ticket moves Hit@k by "
        f"{1 / summary['n_scored']:.2f}: treat differences smaller than that as noise.",
        "",
        "| Configuration | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR | Related@5 | Search ms |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in res:
        m = r["metrics"]
        out.append(
            f"| `{r['config']}` | {m['hit@1']:.2f} | {m['hit@3']:.2f} | {m['hit@5']:.2f} | "
            f"{m['recall@5']:.2f} | {m['mrr']:.2f} | {m['related@5']:.2f} | {r['p50_ms']:.1f} |"
        )

    slices = list(best["by_slice"])
    out += [
        "",
        "## By slice (Hit@3)",
        "",
        "| Configuration | "
        + " | ".join(f"{s} ({best['by_slice'][s]['n']})" for s in slices)
        + " |",
        "|---|" + "---|" * len(slices),
    ]
    for r in res:
        cells = [f"{r['by_slice'][s]['hit@3']:.2f}" if s in r["by_slice"] else "–" for s in slices]
        out.append(f"| `{r['config']}` | " + " | ".join(cells) + " |")

    by_name = {r["config"]: r for r in summary["results"]}
    out += [
        "",
        "## What the reranker changes",
        "",
        "| First search | MRR without | MRR with | Hit@1 without | Hit@1 with |",
        "|---|---|---|---|---|",
    ]
    for r in summary["results"]:
        if r["config"].endswith("/rerank"):
            continue
        rr = by_name.get(r["config"] + "/rerank")
        if rr:
            out.append(
                f"| `{r['config']}` | {r['metrics']['mrr']:.2f} | {rr['metrics']['mrr']:.2f} | "
                f"{r['metrics']['hit@1']:.2f} | {rr['metrics']['hit@1']:.2f} |"
            )

    out += [
        "",
        "## Top-1 misses: look-alikes and near misses",
        "",
        "| Configuration | Top-1 misses | Look-alike first | Right one second |",
        "|---|---|---|---|",
    ]
    for r in res:
        ms = [t["miss"] for t in r["tickets"] if "miss" in t]
        out.append(
            f"| `{r['config']}` | {len(ms)} | {sum(m['hard_negative'] for m in ms)} | "
            f"{sum(m['right_rank'] == 2 for m in ms)} |"
        )

    misses = [t for t in best["tickets"] if "miss" in t]
    out += [
        "",
        f"## Every top-1 miss of the best configuration (`{best['config']}`)",
        "",
        "| Ticket | Slices | Needed | Ranked first (score) | Right one at | Look-alike? |",
        "|---|---|---|---|---|---|",
    ]
    for t in misses:
        top = t["top"][0] if t["top"] else None
        first = f"{top['article_id']} ({top['score']:.3g})" if top else "nothing"
        out.append(
            f"| {t['ticket_id']} | {', '.join(t['slices'])} | {', '.join(t['primary'])} | "
            f"{first} | "
            f"{t['miss']['right_rank'] or f'not in top {DEPTH}'} | "
            f"{'yes' if t['miss']['hard_negative'] else ''} |"
        )
    if not misses:
        out.append("| none | | | | | |")

    if summary["no_answer"]:
        out += ["", "## Tickets with no right answer", ""]
        out.append("What the best configuration returns when nothing in the KB applies:")
        out.append("")
        for t in best["tickets"]:
            if t["ticket_id"] in summary["no_answer"]:
                tops = ", ".join(f"{h['article_id']} ({h['score']:.3g})" for h in t["top"][:3])
                out.append(f"- {t['ticket_id']}: {tops or 'nothing'}")

    if sep := summary.get("no_answer_separation"):
        any_sep = next(iter(sep.values()))
        out += [
            "",
            "## Can a score cutoff spot the no-answer tickets? (H7)",
            "",
            f"{any_sep['n_none']} tickets have no right article, {any_sep['n_some']} have one. "
            "Top-1 scores are on each configuration's own scale. 'Lost' is how many answerable "
            "tickets score no higher than the best-scoring no-answer ticket, so a cutoff that "
            "catches every no-answer ticket would wrongly drop them.",
            "",
            "| Configuration | No-answer median / max | Answerable median | Lost "
            "| Best cutoff gets right |",
            "|---|---|---|---|---|",
        ]
        for r in res:
            s = sep.get(r["config"])
            if s:
                total = s["n_none"] + s["n_some"]
                out.append(
                    f"| `{r['config']}` | {s['none_median']:.3g} / {s['none_max']:.3g} | "
                    f"{s['some_median']:.3g} | {s['some_below_none_max']} of {s['n_some']} | "
                    f"{s['best_correct']} of {total} |"
                )

    idx = summary["index"]
    out += [
        "",
        "## Index",
        "",
        "| Chunking | Chunks | Median words | Max words | Likely cut off (en / multi) |",
        "|---|---|---|---|---|",
    ]
    for name, s in idx["chunkings"].items():
        lt = s["likely_truncated"]
        out.append(
            f"| {name} | {s['chunks']} | {s['median_words']} | {s['max_words']} | "
            f"{lt.get('en', 0)} / {lt.get('multi', 0)} |"
        )
    out += [
        "",
        "Search ms is the median time per ticket with every model output already cached, so "
        "it shows the search itself. The models add, per ticket: "
        + (", ".join(f"{k} {v} ms" for k, v in summary.get("model_ms", {}).items()) or "n/a")
        + ".",
        "",
        "Build time (s, includes loading each model the first time; cached vectors make "
        "rebuilds near-instant): " + ", ".join(f"{k} {v}" for k, v in idx["build_s"].items()),
        "",
    ]
    return "\n".join(out)


# --- the CI gate ------------------------------------------------------------------------------

# The default configuration's scores on all 55 tickets (2026-11-29), minus about one ticket's
# worth: with 54 scored tickets, one ticket moves Hit@k by 0.019. The eval is deterministic,
# so this margin only allows for a new article or label nudging one ticket, and for tiny
# floating-point differences between machines reordering a near-tie.
RETRIEVAL_GATES = {"hit@5": 0.87, "recall@5": 0.82, "mrr": 0.71}


def check_retrieval_gates(summary: dict, config: str = DEFAULT_RETRIEVER) -> list[Gate]:
    result = next(r for r in summary["results"] if r["config"] == config)
    return [
        Gate(
            f"{config} {metric}",
            result["metrics"][metric] >= minimum,
            f"{result['metrics'][metric]:.3f}",
            f">= {minimum:.2f}",
        )
        for metric, minimum in RETRIEVAL_GATES.items()
    ]
