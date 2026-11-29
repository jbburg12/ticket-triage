"""Sonnet's second-opinion labels, the comparison with the drafts, and settling disputes."""

import json

from conftest import FakeClient, fake_response
from typer.testing import CliRunner

from ticket_triage.cli import app
from ticket_triage.evals.dataset import GoldenTicket
from ticket_triage.retrieval.kb import load_articles
from ticket_triage.retrieval.labels import RetrievalLabel, load_labels
from ticket_triage.retrieval.second_opinion import (
    SecondOpinion,
    compare,
    load_second_opinions,
    mark_agreed,
    run_second_opinion,
    wire_schema,
)

TICKET = GoldenTicket(
    id="t003",
    text="Lost my phone, can't get the 2FA code.",
    expected_category="login",
    expected_priority="high",
)


def opinion(ticket_id, primary, related=()):
    return SecondOpinion(
        ticket_id=ticket_id,
        primary=list(primary),
        related=list(related),
        reason="because",
        model="claude-sonnet-5-5",
        prompt="retrieval_label/v1",
    )


def test_schema_only_allows_real_article_ids():
    schema = wire_schema(["a", "b"])
    assert schema["properties"]["primary"]["items"]["enum"] == ["a", "b"]
    assert list(schema["properties"])[0] == "reason"


def test_labelling_sends_kb_and_ticket_and_appends_results(tmp_path):
    articles = load_articles()
    reply = {
        "reason": "Lost device.",
        "primary": ["lost-2fa-device"],
        "related": ["lost-2fa-device", "two-factor-setup"],
    }
    client = FakeClient(fake_response(json.dumps(reply), model="claude-sonnet-5-5"))
    path = tmp_path / "sonnet.jsonl"

    new, failures = run_second_opinion([TICKET], articles, path=path, workers=1, client=client)
    assert failures == []
    assert new[0].primary == ["lost-2fa-device"]
    assert new[0].related == ["two-factor-setup"]  # never both primary and related
    user = client.requests[0]["messages"][0]["content"]
    assert '<article id="lost-2fa-device"' in user and "<ticket>" in user
    assert "Lost my phone" in user

    # Already labelled tickets are skipped, so a rerun costs nothing.
    assert run_second_opinion([TICKET], articles, path=path, client=FakeClient()) == ([], [])
    assert load_second_opinions(path)["t003"].primary == ["lost-2fa-device"]


def test_compare_counts_primary_disputes_and_marks_agreements():
    labels = [
        RetrievalLabel(ticket_id="t1", primary=["a"], related=["x"]),
        RetrievalLabel(ticket_id="t2", primary=["a", "b"]),
        RetrievalLabel(ticket_id="t3", primary=[]),
    ]
    others = {"t1": opinion("t1", ["a"]), "t2": opinion("t2", ["b"])}
    c = compare(labels, others)
    assert c == {
        "compared": 2,
        "agreed": 1,
        "disputed": ["t2"],
        "same_related": 1,  # t2: both empty
        "missing": ["t3"],
    }
    assert mark_agreed(labels, others) == 1
    assert labels[0].checked_by == "sonnet-agreed" and not labels[0].reviewed
    assert labels[1].checked_by is None
    assert mark_agreed(labels, others) == 0  # already marked


def test_review_labels_disputes(tmp_path):
    labels_path = tmp_path / "retrieval_labels.jsonl"
    labels_path.write_text(
        json.dumps({"ticket_id": "t003", "primary": ["lost-2fa-device"], "related": []})
        + "\n"
        + json.dumps({"ticket_id": "t004", "primary": ["reset-email-not-arriving"], "related": []})
        + "\n",
        encoding="utf-8",
    )
    sonnet_path = tmp_path / "retrieval_labels_sonnet.jsonl"
    sonnet_path.write_text(
        opinion("t003", ["lost-2fa-device"]).model_dump_json()
        + "\n"
        + opinion("t004", ["reset-password"]).model_dump_json()
        + "\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(
        app,
        ["review-labels", "--labels", str(labels_path), "--disputes"],
        input="e\nreset-password\n\nslow email\n",
    )
    assert result.exit_code == 0, result.output
    assert "agreed with the draft's primary articles on 1 of 2" in result.output
    assert "----- reset-password -----" in result.output  # only the disputed articles shown
    assert "----- lost-2fa-device -----" not in result.output

    t003, t004 = load_labels(labels_path)
    assert t003.checked_by == "sonnet-agreed" and not t003.reviewed
    assert t004.reviewed and t004.checked_by == "human" and t004.changed_in_review
    assert t004.primary == ["reset-password"]
    assert t004.notes == "Review: dispute, edited: slow email"
