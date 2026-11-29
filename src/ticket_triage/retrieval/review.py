"""`triage review-labels`: review the drafted retrieval labels, one ticket at a time.

For each ticket you first pick the primary articles yourself, *then* see Claude's draft.
That order is the point: agreeing with a draft you've already seen is easy, so your
independent pick is recorded and compared (SPEC-retrieval.md §5).
"""

import random
from pathlib import Path

import typer

from ticket_triage.evals.dataset import GoldenTicket
from ticket_triage.retrieval.kb import SECTIONS, Article
from ticket_triage.retrieval.labels import (
    RetrievalLabel,
    apply_review,
    parse_ids,
    review_progress,
    save_labels,
    suggest,
    wilson_interval,
)
from ticket_triage.retrieval.second_opinion import SecondOpinion, compare, mark_agreed

HELP = (
    "Type article ids separated by commas, or 'none' if no article answers the ticket.\n"
    "  list            show every article id and title\n"
    "  find <word>     show articles whose id or title contains the word\n"
    "  show <id>       print an article\n"
)


def run_review(
    labels: list[RetrievalLabel],
    tickets: dict[str, GoldenTicket],
    articles: dict[str, Article],
    labels_path: Path,
    only: set[str] | None = None,
) -> None:
    """Review every unreviewed label, or only those whose ticket id is in `only` (a sample)."""

    def in_scope(lbl: RetrievalLabel) -> bool:
        return only is None or lbl.ticket_id in only

    todo = [i for i, lbl in enumerate(labels) if in_scope(lbl) and not lbl.reviewed]
    p = review_progress([lbl for lbl in labels if in_scope(lbl)])
    scope = "" if only is None else f" in the sample of {p['total']}"
    typer.echo(f"{p['reviewed']} reviewed{scope}, {len(todo)} to go.")
    typer.echo("Ctrl+C to stop; every answer is saved as you go.\n")
    typer.echo(HELP)

    for n, i in enumerate(todo, start=1):
        draft = labels[i]
        ticket = tickets[draft.ticket_id]
        typer.echo("=" * 70)
        typer.echo(
            f"[{n}/{len(todo)}] {ticket.id}  ({ticket.expected_category}, "
            f"{ticket.expected_priority}; {', '.join(ticket.tags)})\n"
        )
        typer.echo(ticket.text + "\n")

        blind = _ask_ids("Which articles does an agent NEED to answer this?", articles)

        typer.echo("\nClaude's draft:")
        _print_ids("primary", draft.primary, articles)
        _print_ids("related", draft.related, articles)
        if draft.notes:
            typer.echo(f"  notes:   {draft.notes}")
        same = set(blind) == set(draft.primary)
        typer.echo(
            "\n✓ Your pick matches the draft's primary."
            if same
            else "\n≠ Your pick differs from the draft's primary."
        )

        choice = _ask_choice(default="k" if same else None)
        if choice == "k":
            primary, related = draft.primary, draft.related
        elif choice == "m":
            primary, related = blind, draft.related
        else:
            primary = _ask_ids("Primary", articles, default=", ".join(draft.primary))
            related = _ask_ids("Related", articles, default=", ".join(draft.related))
        note = typer.prompt("Note (optional)", default="", show_default=False)

        labels[i] = apply_review(
            draft, blind_primary=blind, primary=primary, related=related, note=note
        )
        save_labels(labels, labels_path)
        typer.echo("Saved." + (" (changed from the draft)" if labels[i].changed_in_review else ""))
        typer.echo()

    p = review_progress([lbl for lbl in labels if in_scope(lbl)])
    typer.echo(f"Reviewed {p['reviewed']} of {p['total']}{scope}. Changed {p['changed']} drafts.")
    if p["blind_total"]:
        typer.echo(
            f"Your blind pick matched a draft you kept unchanged on {p['blind_matched_draft']} "
            f"of {p['blind_total']} tickets."
        )
    if only is not None and p["reviewed"] == p["total"]:
        low, high = wilson_interval(p["changed"], p["total"])
        typer.echo(
            f"\nYou changed {p['changed']} of {p['total']} sampled drafts "
            f"({p['changed'] / p['total']:.0%}). For all {len(labels)} drafts, the share that "
            f"needs changing is probably between {low:.0%} and {high:.0%} (95% interval)."
        )


def run_disputes(
    labels: list[RetrievalLabel],
    tickets: dict[str, GoldenTicket],
    articles: dict[str, Article],
    others: dict[str, SecondOpinion],
    labels_path: Path,
) -> None:
    """Settle the tickets where Claude's draft and Sonnet disagree on the primary articles.

    The two labels are shown as A and B, in an order fixed per ticket, without saying which
    model wrote which, so you judge the label and not the labeller. You only read the
    articles in dispute, not the whole knowledge base.
    """
    newly_agreed = mark_agreed(labels, others)
    save_labels(labels, labels_path)
    c = compare(labels, others)
    typer.echo(
        f"Sonnet agreed with the draft's primary articles on {c['agreed']} of {c['compared']} "
        f"tickets ({newly_agreed} newly marked as checked)."
    )
    if c["missing"]:
        typer.echo(f"No Sonnet label yet for {len(c['missing'])}; run `triage second-opinion`.")
    todo = [
        i for i, lbl in enumerate(labels) if lbl.ticket_id in c["disputed"] and not lbl.reviewed
    ]
    typer.echo(f"{len(c['disputed'])} disputed, {len(todo)} still to settle.")
    typer.echo("Ctrl+C to stop; every answer is saved as you go.\n")

    outcomes = {"draft": 0, "sonnet": 0, "edited": 0}
    for n, i in enumerate(todo, start=1):
        draft, other = labels[i], others[labels[i].ticket_id]
        ticket = tickets[draft.ticket_id]
        typer.echo("=" * 70)
        typer.echo(f"[{n}/{len(todo)}] {ticket.id}  ({', '.join(ticket.tags) or 'no tags'})\n")
        typer.echo(ticket.text + "\n")

        options = [
            ("draft", draft.primary, draft.related, draft.notes),
            ("sonnet", other.primary, other.related, other.reason),
        ]
        random.Random(draft.ticket_id).shuffle(options)
        for letter, (_, primary, related, why) in zip("AB", options, strict=True):
            typer.echo(f"Label {letter}:")
            _print_ids("primary", primary, articles)
            _print_ids("related", related, articles)
            typer.echo(f"  why:     {why}\n")

        in_dispute = list(dict.fromkeys([*options[0][1], *options[1][1]]))
        for article_id in in_dispute:
            a = articles[article_id]
            typer.echo(f"----- {a.id} -----\n# {a.title}\n\n{a.body}\n")

        choice = _ask_letter()
        if choice == "e":
            typer.echo(HELP)
            primary = _ask_ids("Primary", articles, default=", ".join(draft.primary))
            related = _ask_ids("Related", articles, default=", ".join(draft.related))
            source = "edited"
        else:
            source, primary, related, _ = options[0 if choice == "a" else 1]
        if choice != "e":
            typer.echo(
                f"Label {choice.upper()} was {'Claude' if source == 'draft' else 'Sonnet'}'s."
            )
        note = typer.prompt("Note (optional)", default="", show_default=False)
        settled = {"draft": "kept the draft", "sonnet": "took Sonnet's", "edited": "edited"}
        labels[i] = apply_review(
            draft,
            blind_primary=None,
            primary=primary,
            related=related,
            note=f"dispute, {settled[source]}" + (f": {note}" if note else ""),
        )
        outcomes[source] += 1
        save_labels(labels, labels_path)
        typer.echo("Saved.\n")

    if any(outcomes.values()):
        typer.echo(
            f"Settled {sum(outcomes.values())}: kept the draft {outcomes['draft']}, took Sonnet's "
            f"{outcomes['sonnet']}, edited {outcomes['edited']}."
        )


def _ask_letter() -> str:
    while True:
        answer = typer.prompt("Which is right: [a], [b], or [e]dit your own").strip().lower()[:1]
        if answer in ("a", "b", "e"):
            return answer


def _ask_choice(default: str | None) -> str:
    while True:
        answer = (
            typer.prompt(
                "[k]eep draft, use [m]y pick as primary (draft's related kept), or [e]dit both",
                default=default,
            )
            .strip()
            .lower()[:1]
        )
        if answer in ("k", "m", "e"):
            return answer


def _ask_ids(question: str, articles: dict[str, Article], default: str | None = None) -> list[str]:
    known = set(articles)
    while True:
        # With no default, an empty answer re-prompts: "no article" must be typed as 'none',
        # so a stray Enter can't record it.
        text = typer.prompt(question, default=default, show_default=bool(default))
        command, _, arg = text.strip().partition(" ")
        if command == "list":
            _print_catalog(articles)
        elif command == "find":
            hits = [
                a
                for a in articles.values()
                if arg.lower() in a.id or arg.lower() in a.title.lower()
            ]
            for a in hits or []:
                typer.echo(f"  {a.id:32} {a.title}")
            if not hits:
                typer.echo("  no matches")
        elif command == "show":
            article = articles.get(arg.strip())
            typer.echo(
                f"\n# {article.title}\n\n{article.body}\n" if article else f"  no article {arg!r}"
            )
        else:
            ids, unknown = parse_ids(text, known)
            if not unknown:
                return ids
            for u in unknown:
                hint = suggest(u, known)
                typer.echo(
                    f"  unknown id {u!r}"
                    + (
                        f": did you mean {', '.join(hint)}?"
                        if hint
                        else ". Type 'list' to see them all."
                    )
                )


def _print_ids(label: str, ids: list[str], articles: dict[str, Article]) -> None:
    if not ids:
        typer.echo(f"  {label + ':':8} (none)")
    for n, i in enumerate(ids):
        typer.echo(f"  {(label + ':') if n == 0 else '':8} {i:32} {articles[i].title}")


def _print_catalog(articles: dict[str, Article]) -> None:
    for section in SECTIONS:
        typer.echo(f"\n  {section}")
        for a in articles.values():
            if a.section == section:
                typer.echo(f"    {a.id:32} {a.title}")
    typer.echo()
