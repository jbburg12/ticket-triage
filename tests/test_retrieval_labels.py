"""The knowledge base, the retrieval labels, and the `triage review-labels` tool."""

import json
import re

from typer.testing import CliRunner

from ticket_triage.cli import app
from ticket_triage.config import DATA_DIR
from ticket_triage.evals.dataset import load_golden
from ticket_triage.retrieval.kb import load_articles
from ticket_triage.retrieval.labels import (
    RetrievalLabel,
    apply_review,
    load_labels,
    parse_ids,
    review_progress,
    sample_ids,
    save_labels,
    suggest,
    wilson_interval,
)

KNOWN = {"lost-2fa-device", "two-factor-setup", "reset-password", "refund-policy"}


# --- the data files ----------------------------------------------------------------------


def test_every_article_loads_and_every_link_resolves():
    articles = load_articles()
    assert 40 <= len(articles) <= 60
    for a in articles.values():
        for link in re.findall(r"\]\(([^)]+)\)", a.body):
            assert link in articles, f"{a.id} links to missing article {link!r}"


def test_every_ticket_has_one_label_and_labels_name_real_articles():
    articles = load_articles()
    tickets = [*load_golden(), *load_golden(DATA_DIR / "holdout.jsonl")]
    labels = load_labels()
    assert sorted(lbl.ticket_id for lbl in labels) == sorted(t.id for t in tickets)
    for lbl in labels:
        for a in [*lbl.primary, *lbl.related]:
            assert a in articles, f"{lbl.ticket_id}: unknown article {a!r}"
        assert not set(lbl.primary) & set(lbl.related), lbl.ticket_id


# --- parsing what the reviewer types -------------------------------------------------------


def test_parse_ids_splits_dedupes_and_reports_unknown():
    assert parse_ids("lost-2fa-device, two-factor-setup lost-2fa-device", KNOWN) == (
        ["lost-2fa-device", "two-factor-setup"],
        [],
    )
    assert parse_ids("reset-password, nope", KNOWN) == (["reset-password", "nope"], ["nope"])
    for nothing in ["none", "None", "-", "  "]:
        assert parse_ids(nothing, KNOWN) == ([], [])


def test_suggest_finds_typos_and_substrings():
    assert "lost-2fa-device" in suggest("lost-2fa-devise", KNOWN)
    assert "lost-2fa-device" in suggest("2fa", KNOWN)


# --- applying a review -----------------------------------------------------------------------

DRAFT = RetrievalLabel(
    ticket_id="t003", primary=["lost-2fa-device"], related=["two-factor-setup"], notes="Lost phone."
)


def test_keeping_the_draft_is_not_a_change():
    out = apply_review(
        DRAFT, blind_primary=["lost-2fa-device"], primary=DRAFT.primary, related=DRAFT.related
    )
    assert out.reviewed and not out.changed_in_review
    assert out.blind_primary == ["lost-2fa-device"]
    assert out.notes == "Lost phone."


def test_a_different_primary_is_a_change_and_related_never_repeats_primary():
    out = apply_review(
        DRAFT,
        blind_primary=["two-factor-setup"],
        primary=["two-factor-setup"],
        related=DRAFT.related,
        note="setup page is enough",
    )
    assert out.changed_in_review
    assert out.related == []  # two-factor-setup moved to primary
    assert out.notes == "Lost phone. Review: setup page is enough"


def test_order_alone_is_not_a_change():
    draft = DRAFT.model_copy(update={"primary": ["a", "b"]})
    out = apply_review(draft, blind_primary=["b", "a"], primary=["b", "a"], related=draft.related)
    assert not out.changed_in_review


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "labels.jsonl"
    reviewed = apply_review(DRAFT, blind_primary=[], primary=DRAFT.primary, related=DRAFT.related)
    save_labels([DRAFT, reviewed], path)
    assert load_labels(path) == [DRAFT, reviewed]
    assert "blind_primary" not in path.read_text(encoding="utf-8").splitlines()[0]


def test_progress_counts_changes_and_blind_matches():
    kept = apply_review(
        DRAFT, blind_primary=DRAFT.primary, primary=DRAFT.primary, related=DRAFT.related
    )
    accepted_after_disagreeing = apply_review(
        DRAFT, blind_primary=["reset-password"], primary=DRAFT.primary, related=DRAFT.related
    )
    changed = apply_review(
        DRAFT, blind_primary=["reset-password"], primary=["reset-password"], related=[]
    )
    p = review_progress([DRAFT, kept, accepted_after_disagreeing, changed])
    assert p == {
        "total": 4,
        "reviewed": 3,
        "changed": 1,
        "blind_matched_draft": 1,
        "blind_total": 3,
    }


# --- the interactive tool, end to end ----------------------------------------------------------


def test_review_labels_command(tmp_path):
    path = tmp_path / "labels.jsonl"
    path.write_text(
        "\n".join(
            json.dumps(row)
            for row in [
                {
                    "ticket_id": "t003",
                    "primary": ["lost-2fa-device"],
                    "related": ["two-factor-setup"],
                },
                {
                    "ticket_id": "t004",
                    "primary": ["reset-email-not-arriving"],
                    "related": ["reset-password"],
                },
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    answers = [
        # t003: a stray Enter re-prompts, then a pick that matches; Enter keeps the draft.
        "",
        "lost-2fa-device",
        "",
        "",
        # t004: a typo is rejected, then a different pick; use mine, with a note.
        "reset-pasword",
        "reset-password",
        "m",
        "email arrives, just slowly",
    ]
    result = CliRunner().invoke(
        app, ["review-labels", "--labels", str(path)], input="\n".join(answers) + "\n"
    )
    assert result.exit_code == 0, result.output
    assert "did you mean reset-password" in result.output
    assert "matched a draft you kept unchanged on 1 of 2" in result.output

    t003, t004 = load_labels(path)
    assert t003.reviewed and not t003.changed_in_review
    assert t004.reviewed and t004.changed_in_review
    assert t004.primary == ["reset-password"] and t004.related == []
    assert t004.blind_primary == ["reset-password"]
    assert t004.notes == "Review: email arrives, just slowly"


# --- reviewing a random sample ----------------------------------------------------------------


def test_sample_is_stable_and_ignores_file_order():
    labels = [RetrievalLabel(ticket_id=f"t{i:03}", primary=[]) for i in range(55)]
    picked = sample_ids(labels, 15, seed=0)
    assert len(picked) == 15
    assert sample_ids(list(reversed(labels)), 15, seed=0) == picked
    assert sample_ids(labels, 15, seed=1) != picked
    assert len(sample_ids(labels, 100)) == 55  # asking for more than there are takes all


def test_wilson_interval():
    low, high = wilson_interval(0, 15)
    assert low == 0.0 and 0.15 < high < 0.25  # no changes in 15 still allows ~20%
    low, high = wilson_interval(3, 15)
    assert low < 0.2 < high


def test_review_labels_sample_reviews_only_the_sample(tmp_path):
    path = tmp_path / "labels.jsonl"
    rows = [
        {"ticket_id": tid, "primary": ["reset-password"], "related": []} for tid in ("t003", "t004")
    ]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    picked = sample_ids([RetrievalLabel.model_validate(r) for r in rows], 1)

    result = CliRunner().invoke(
        app,
        ["review-labels", "--labels", str(path), "--sample", "1"],
        input="reset-password\n\n\n",  # matching pick, keep, no note
    )
    assert result.exit_code == 0, result.output
    assert "0 reviewed in the sample of 1, 1 to go" in result.output
    assert "You changed 0 of 1 sampled drafts" in result.output
    assert {lbl.ticket_id for lbl in load_labels(path) if lbl.reviewed} == picked
