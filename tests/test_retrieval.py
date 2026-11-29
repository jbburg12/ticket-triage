"""Chunking, BM25, RRF, the retriever and the retrieval metrics.

A fake embedder and reranker stand in for the real models, so these tests need no network
and no model download.
"""

import math

import numpy as np
import pytest

from ticket_triage.evals.dataset import GoldenTicket
from ticket_triage.retrieval.bm25 import BM25, tokenize
from ticket_triage.retrieval.chunking import chunk_by_heading, chunk_fixed, chunk_whole, plain
from ticket_triage.retrieval.dense import normalize
from ticket_triage.retrieval.evaluate import (
    classify_miss,
    render_retrieval,
    run_retrieval_eval,
    score_ticket,
    ticket_slices,
)
from ticket_triage.retrieval.hybrid import rrf
from ticket_triage.retrieval.index import Config, Indexes, all_configs
from ticket_triage.retrieval.kb import Article
from ticket_triage.retrieval.labels import RetrievalLabel


def article(id, body, title=None):
    return Article(id, title or id.replace("-", " ").title(), "getting-started", "all", "", body)


# --- chunking ----------------------------------------------------------------------------------

DOC = article(
    "lost-2fa-device",
    "Intro text.\n\n## Use a backup code\n\nType it in.\n\n## Empty\n\n## Ask an admin\n\n"
    "See [the reset page](reset-password).",
    title="Lost your phone",
)


def test_links_become_their_text():
    assert plain("See [the reset page](reset-password).") == "See the reset page."


def test_whole_article_is_one_chunk_with_the_title():
    (c,) = chunk_whole(DOC)
    assert c.id == "lost-2fa-device#0" and c.text.startswith("Lost your phone\n\n")
    assert "reset-password" not in c.text


def test_heading_chunks_keep_the_intro_skip_empty_sections_and_carry_a_header():
    chunks = chunk_by_heading(DOC)
    assert [c.heading for c in chunks] == ["", "Use a backup code", "Ask an admin"]
    assert chunks[0].text == "Lost your phone\n\nIntro text."
    assert chunks[1].text == "Lost your phone: Use a backup code\n\nType it in."
    assert [c.id for c in chunks] == [f"lost-2fa-device#{i}" for i in range(3)]


def test_fixed_chunks_overlap():
    doc = article("long", " ".join(f"w{i}" for i in range(25)))
    chunks = chunk_fixed(doc, size=10, overlap=3)
    windows = [c.text.split("\n\n")[1].split() for c in chunks]
    assert windows[0] == [f"w{i}" for i in range(10)]
    assert windows[1][0] == "w7"  # starts 3 words before the end of the first window
    assert windows[-1][-1] == "w24"  # nothing lost at the end
    assert len(chunk_fixed(article("short", "just a few words"), size=10, overlap=3)) == 1


# --- BM25 ----------------------------------------------------------------------------------------


def test_tokenize_lowercases_drops_stopwords_and_plurals():
    assert tokenize("The Invoices are NOT arriving, ß ok?") == ["invoice", "arriving", "ß", "ok"]
    assert tokenize("access class") == ["access", "class"]  # "ss" isn't a plural


def test_bm25_matches_a_hand_calculation():
    bm25 = BM25(["cat sat", "dog sat", "cat cat"], k1=1.5, b=0.75)
    idf = math.log(1 + (3 - 2 + 0.5) / (2 + 0.5))  # "cat" is in 2 of 3 documents
    # All documents have length 2 = the average, so the length term is k1 * 1 = 1.5.
    expected = [idf * 1 * 2.5 / (1 + 1.5), 0.0, idf * 2 * 2.5 / (2 + 1.5)]
    assert bm25.scores("cat") == pytest.approx(expected)
    assert bm25.scores("unicorn").tolist() == [0, 0, 0]


def test_bm25_prefers_rare_words_and_short_documents():
    bm25 = BM25(["okta sso sign", "sign sign sign", "okta sso sign in a much longer text here"])
    s = bm25.scores("okta sign")
    assert s[0] > s[2] > s[1]


# --- fusion ------------------------------------------------------------------------------------


def test_rrf_rewards_agreement():
    fused = rrf([["a", "b", "c"], ["b", "c", "a"]], k=60)
    assert fused["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert max(fused, key=fused.get) == "b"  # 2nd and 1st beats 1st and 3rd
    assert rrf([["a"], []]) == {"a": pytest.approx(1 / 61)}


# --- configurations and the retriever -----------------------------------------------------------


def test_thirty_configurations_with_round_trip_names():
    configs = all_configs()
    assert len(configs) == 30 and len({c.name for c in configs}) == 30
    for c in configs:
        assert Config.parse(c.name) == c
    assert Config.parse("heading/hybrid-multi/rerank") == Config("heading", "hybrid", "multi", True)
    with pytest.raises(ValueError):
        Config("whole", "bm25", "en")
    with pytest.raises(ValueError):
        Config("whole", "dense")


VOCAB = ["phone", "code", "invoice", "refund", "password", "telefono"]


class FakeEmbedder:
    """Bag of words over a tiny vocabulary, with "telefono" meaning the same as "phone":
    just enough to tell meaning-based search from keyword search."""

    key = "en"

    def _vec(self, text):
        words = tokenize(text)
        v = np.array([words.count(w) for w in VOCAB], dtype=float)
        v[0] += v[5]
        v[5] = 0
        return v + 1e-3  # never all zero

    def embed_queries(self, texts):
        return normalize(np.stack([self._vec(t) for t in texts]))

    def embed_passages(self, texts):
        return self.embed_queries(texts)


class FakeReranker:
    """Scores a passage by how many times it says "refund"."""

    def score(self, query, passages):
        return [float(p.lower().count("refund")) for p in passages]


ARTICLES = {
    a.id: a
    for a in [
        article("lost-phone", "Lost your phone? Use a backup code.\n\n## More\n\nPhone phone."),
        article("invoices", "Find every invoice and download it."),
        article("refunds", "Refund rules. A refund takes ten days. Refund refund."),
        article("passwords", "Reset your password from the sign-in page."),
    ]
}


def make_indexes():
    return Indexes(ARTICLES, {"en": FakeEmbedder()}, FakeReranker())


def test_article_level_results_take_the_best_chunk_and_never_repeat():
    hits = make_indexes().retriever(Config("heading", "bm25")).search("phone", k=5)
    assert [h.article_id for h in hits] == ["lost-phone"]  # two chunks match; one article
    assert hits[0].chunk.heading == "More"  # "phone phone" outscores the intro


def test_bm25_finds_nothing_without_shared_words_but_dense_does():
    idx = make_indexes()
    assert idx.retriever(Config("whole", "bm25")).search("telefono", k=3) == []
    dense = idx.retriever(Config("whole", "dense", "en")).search("telefono", k=3)
    assert dense[0].article_id == "lost-phone"
    hybrid = idx.retriever(Config("whole", "hybrid", "en")).search("telefono", k=3)
    assert hybrid[0].article_id == "lost-phone"


def test_reranker_reorders_the_shortlist():
    idx = make_indexes()
    plain_hits = idx.retriever(Config("whole", "dense", "en")).search("phone", k=4)
    reranked = idx.retriever(Config("whole", "dense", "en", rerank=True)).search("phone", 4)
    assert plain_hits[0].article_id == "lost-phone"
    assert reranked[0].article_id == "refunds"


# --- metrics -------------------------------------------------------------------------------------


def test_score_ticket():
    m = score_ticket(["x", "a", "y", "b"], primary=["a", "b"], related=["x"])
    assert m["hit@1"] == 0 and m["hit@3"] == 1
    assert m["recall@3"] == 0.5 and m["recall@5"] == 1
    assert m["mrr"] == 0.5
    assert m["related@5"] == 1
    assert score_ticket(["x"] * 3, primary=["a"], related=[])["mrr"] == 0


def test_classify_miss_spots_look_alikes():
    miss = classify_miss(
        ["sms-codes-not-arriving", "authenticator-codes-rejected"], ["authenticator-codes-rejected"]
    )
    assert miss == {"top1": "sms-codes-not-arriving", "right_rank": 2, "hard_negative": True}
    assert classify_miss([], ["a"]) == {"top1": None, "right_rank": None, "hard_negative": False}


def test_slices_add_exact_terms_and_long_pages():
    t = GoldenTicket(
        id="t1",
        text="Error 500 on CSV export",
        expected_category="bug",
        expected_priority="high",
        tags=["clear", "es"],
    )
    label = RetrievalLabel(ticket_id="t1", primary=["known-issues"])
    assert ticket_slices(t, label) == ["clear", "exact_terms", "long_pages"]


def test_eval_end_to_end_with_fakes():
    tickets = [
        GoldenTicket(
            id="t1",
            text="I lost my phone",
            expected_category="login",
            expected_priority="high",
            tags=["clear"],
        ),
        GoldenTicket(
            id="t2",
            text="Where is my refund?",
            expected_category="billing",
            expected_priority="low",
            tags=["clear"],
        ),
        GoldenTicket(
            id="t3",
            text="This is terrible.",
            expected_category="other",
            expected_priority="low",
            tags=["ambiguous"],
        ),
    ]
    labels = {
        "t1": RetrievalLabel(ticket_id="t1", primary=["lost-phone"], checked_by="human"),
        "t2": RetrievalLabel(ticket_id="t2", primary=["refunds"], checked_by="sonnet-agreed"),
        "t3": RetrievalLabel(ticket_id="t3", primary=[]),
    }
    configs = [Config("whole", "bm25"), Config("heading", "dense", "en", rerank=True)]
    summary = run_retrieval_eval(tickets, labels, make_indexes(), configs, dataset="toy")
    bm25 = summary["results"][0]
    assert bm25["config"] == "whole/bm25"
    assert bm25["metrics"]["hit@1"] == 1.0  # t3 has no primary: reported, not scored
    assert summary["no_answer"] == ["t3"] and summary["n_scored"] == 2
    assert summary["labels"] == {"sonnet_agreed": 1, "human": 1, "unchecked": 1}
    report = render_retrieval(summary)
    assert "| `whole/bm25` | 1.00 |" in report
    assert "## Tickets with no right answer" in report and "- t3:" in report


def test_retrieval_gates():
    from ticket_triage.retrieval.evaluate import RETRIEVAL_GATES, check_retrieval_gates

    ok = {m: v + 0.01 for m, v in RETRIEVAL_GATES.items()}
    summary = {"results": [{"config": "whole/bm25", "metrics": ok}]}
    assert all(g.passed for g in check_retrieval_gates(summary, "whole/bm25"))
    summary["results"][0]["metrics"] = {**ok, "mrr": RETRIEVAL_GATES["mrr"] - 0.01}
    assert [g.passed for g in check_retrieval_gates(summary, "whole/bm25")] == [True, True, False]
