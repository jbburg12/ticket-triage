# Spec: RAG phase 1, a knowledge base and a retrieval eval

Status: **built and run** · 2026-11-29. Results and the hypothesis check are in §15. Builds on [SPEC.md](SPEC.md), which listed retrieval as out of scope. Once this is approved, SPEC.md §1 gets a note pointing here.

## 1. Goal

Give the triage system something to retrieve, and measure retrieval on its own, before any model sees the results.

RAG has two halves: **retrieval** (find the right documents) and **generation** (write an answer from them). When a RAG answer is wrong, you can't tell which half failed unless you measured retrieval separately. Phase 1 builds and measures only the first half:

1. A knowledge base: the help center of the fictional product, [Fernwork](PRODUCT.md).
2. Labels that say which articles each ticket *should* retrieve.
3. Several retrieval methods, built by hand.
4. An eval that scores each method against the labels and writes a comparison report.

**A KB this small wouldn't need RAG in production.** It fits in one prompt, and phase 2 tests exactly that (§14). Building retrieval here is for learning how it works and how to measure it.

**Phase 1 makes no LLM calls.** Retrieval is embeddings and arithmetic, so the eval is free, fast and deterministic. The same configuration gives the same numbers every run, unlike the triage eval.

### What you'll learn

- How documents become something searchable: chunking, embeddings, an index.
- Keyword search (BM25) vs meaning-based search (dense embeddings), and when each wins.
- Why mixing the two (hybrid search) is the common default.
- How retrieval is measured: hit rate, recall@k, MRR.
- What breaks retrieval: other languages, vague tickets, documents that look alike.

## 2. The product

The tickets never said what the product was. [PRODUCT.md](PRODUCT.md) now does: **Fernwork, a project and billing workspace for small agencies**, based in Lisbon, with Free, Solo, Pro, Team and Business plans.

It was written backwards from the 55 existing tickets, so every ticket still fits and **no label changes**. It also lists what the product *doesn't* do, because those features are feature requests in the tickets and must stay missing. It also lists the known bugs the help center admits to.

The triage prompt stays as it is (`triage/v3`, "a software-as-a-service product"). Naming Fernwork in the prompt would change the triage eval, so that waits for phase 2.

## 3. Scope

**In scope**

- `kb/`: about 50 help-center articles written from PRODUCT.md
- `data/retrieval_labels.jsonl`: relevant articles for each golden and held-out ticket
- `src/ticket_triage/retrieval/`: chunking, BM25, dense search, hybrid search
- `triage retrieve` and `triage retrieval-eval` commands
- a report comparing configurations: `results/retrieval/<dataset>.md`
- unit tests that need no network and no model download

**Out of scope (later phases)**

- Putting retrieved articles into the triage prompt, and grounded or cited replies (phase 2)
- Any LLM step in retrieval, such as rewriting the query or LLM reranking (phase 2)
- Retrieving similar past tickets as few-shot examples (phase 3)
- LangChain and LangGraph (phases 4 and 5). Phase 1 is built by hand on purpose, so the LangChain version later has something to be compared against.
- A vector database. About 300 chunks fit in a numpy array, and brute-force search takes microseconds.
- Retrieval in the web UI

## 4. The knowledge base

### Format

One Markdown file per article in `kb/`, named by a stable slug, with front matter in the same `key: value` style as `prompts/`:

```markdown
---
id: lost-2fa-device
title: Lost your phone or 2FA device
section: sign-in-and-security
plans: all
updated: 2026-09-14
---
If you can't get a two-factor code because you lost your phone, ...

## Use a backup code
...

## If you don't have your backup codes
...
```

### Authoring rules

- **Consistent with PRODUCT.md.** No article contradicts it. Articles may add small operational details, such as how long a reset link lasts. Each one is then listed in PRODUCT.md's "Details added by the knowledge base" section, so it stays the single source of truth.
- **Consistent with the labels.** No article may turn a labelled bug into documented behaviour. For example, the 1,000-row CSV export limit is a known *bug*, not a plan limit, because h10 is labelled `bug`.
- **All in English.** Many real help centers are. It makes the 7 non-English tickets a real test of searching across languages.
- **Varied length and shape,** so chunking matters. Most articles are 150–500 words. A few are long pages with several topics (the plans and pricing page, "Known issues"), and a few are very short.
- **Hard negatives on purpose.** Some pairs of articles look alike but answer different problems: authenticator app codes vs SMS codes, password reset vs SSO sign-in, duplicate charge vs seat count, CSV export vs (missing) CSV import. Top-1 retrieval should struggle on these.
- **Not every ticket has an answer.** Only the vague h21 has no primary article. The drafts left three more empty, but the 2026-11-28 bug rule (§5) gives a bug that no article covers `reporting-a-bug` as its primary, so h14, h15 and t028 now have one. Some other new bugs (t006, h08, h19) aren't known issues either, but a specific article still helps the agent, so that article is primary. One ticket is too few to test how a retriever behaves when there's nothing good to find. Phase 2 adds tickets for that (§7, §14).
- Drafted by Claude and reviewed by you, the same way the tickets were. About 50 articles (Q3).

### Planned articles (49)

| Section | Articles |
|---|---|
| Getting started | What is Fernwork · Projects and tasks (one assignee per task) · Comments, mentions and attachments · Activity feed and time zones · Calendar view · Mobile apps: what's different |
| Reports, files and data | Generating and scheduling reports · Uploading files and storage limits · Exporting to CSV · Exporting to PDF · Importing data (there's no CSV import; use the API) · Archiving and deleting tasks · Restoring deleted items and backups · Public API overview |
| Invoicing your clients | Creating a client invoice · Invoice line items and templates · Company details and logo on invoices |
| Your Fernwork subscription | Plans and pricing (long) · The free plan and trial · How seats work · Changing plans and proration · Cancelling your subscription · Refund policy · Duplicate or unexpected charges · Downloading Fernwork invoices and receipts · Updating your payment method · VAT and tax IDs · Failed payments and read-only workspaces |
| Sign-in and security | Resetting your password · The reset email didn't arrive · Reset link says expired · Setting up two-factor authentication · Lost your phone or 2FA device · Authenticator codes rejected (clock sync) · SMS codes not arriving · Setting up SSO (Okta, Entra ID, Google) · SSO sign-in loops back to the login page · Staying signed in and sessions · Suspicious sign-in alerts · Securing a compromised account · Account locked after too many attempts |
| Help and contact | Contacting support and support hours · Status page and incidents · Sales, demos, press and partnerships · Feature requests and the public roadmap · Reporting a bug · Supported browsers and screens · Interface languages · Known issues (long) |

## 5. Retrieval labels

`data/retrieval_labels.jsonl`, one line per ticket:

```json
{"ticket_id": "t016", "primary": ["how-seats-work", "export-csv"], "related": ["feature-requests-roadmap", "refund-policy"], "notes": "Seats vs users drives priority; export-csv has the Excel section.", "reviewed": false, "changed_in_review": false}
```

- **`primary`:** articles an agent would need to answer the ticket. Multi-issue tickets can have several.
- **`related`:** useful but not needed. These count for partial credit only.
- **Missing features:** when an article has its own section on a missing feature *and that section gives the agent something to offer*, such as a workaround, the article is primary and the roadmap is related. For example, export-csv's "Excel files" section says Excel opens CSV files, and projects-and-tasks' "Repeating work" section suggests duplicating a project. A section that only says the feature is planned doesn't count: dark mode's "Appearance" section adds nothing to the roadmap, so for dark mode the roadmap is primary and supported-browsers-screens is related (decided 2026-11-28, t007, t017, h10). Otherwise the roadmap is primary.
- **New bugs (rule decided 2026-11-28):** a bug report that no article covers specifically has `reporting-a-bug` as primary, because the agent needs it to ask for the right details. If a specific article covers the problem, that article is primary and `reporting-a-bug` is at most related. In a multi-issue ticket, this applies to the bug part (t019).
- **Empty `primary`:** nothing in the knowledge base helps an agent answer the ticket. Those tickets are reported separately (§7).

**Process, in this order:**

1. Write the knowledge base.
2. Claude drafts a label for all 55 tickets, each with a one-line reason in `notes`. The drafts come from the tickets, the articles and PRODUCT.md only, and are written before any retrieval code exists. If retrieval results are visible while labelling, they leak into the labels.
3. You review every line, again before any retriever runs. Judge each ticket fresh: read the ticket, decide what an agent would need, *then* look at the draft. Agreeing with a draft by default is the main risk of this approach. Each line gets `"reviewed": true`, and any line you change gets `"changed_in_review": true`, so the report can say how many drafts you corrected.

   **Or review a random sample:** `uv run triage review-labels --sample 15`. A fixed seed (`--seed`, default 0) picks the same tickets every time, so you can stop and resume. When the sample is done, the tool prints the share of sampled drafts you changed, with a 95% interval for all 55. If the interval is acceptably low, the rest stay as drafted, and the eval report must say "labels: N of 55 human-reviewed (random sample), estimated draft error rate X–Y%". If it's too high, review the rest. Either way, sample first and pick the sample before looking at any results.

   **Or use a second opinion (the chosen route, 2026-11-28):** nobody is expected to know all 49 articles, so Sonnet labels every ticket independently with `uv run triage second-opinion` (prompt `retrieval_label/v1`, results in `data/retrieval_labels_sonnet.jsonl`). It sees the knowledge base and the ticket, never the drafts, and can only name real article ids. Where Sonnet and the draft agree on the primary articles, the label is accepted and marked `"checked_by": "sonnet-agreed"`. Where they disagree, you settle it with `uv run triage review-labels --disputes`. That shows the two labels as A and B without saying which model wrote which, plus the full text of only the articles in dispute. Settled lines get `"reviewed": true, "checked_by": "human"`. The eval report must say "labels: N agreed by two Claude models without human review, M settled by a human". Both labellers are Claude models and can share blind spots, so agreement is evidence, not proof.

   First run: Sonnet agreed on 41 of 55 tickets and disagreed on 14, for $2.51.

   **Outcome (2026-11-28): the labels are frozen.** 39 were accepted on Sonnet's agreement without a human looking. 16 were checked by you: 11 disputes (5 drafts kept, 6 of Sonnet's taken) plus 5 changed by two rules decided along the way, the bug rule and the missing-features clarification. In all, 11 of the 55 drafts changed. 43 tickets have one primary article, 9 have two, 2 have three, and only h21 has none.
4. Freeze the labels. After that, a label changes only when it was wrong, never to match a retriever, which is the same rule as for the triage labels.

**Development set vs test set.** Tune on the 30 golden tickets. Report the 25 held-out tickets as the honest number. The held-out set has been "spent" for prompt tuning, but not for retrieval, which has never seen it. The same rule applies as before: once its misses shape a change, it's part of tuning.

## 6. What gets compared

Each configuration is one choice from each row:

| Choice | Options | What it teaches |
|---|---|---|
| **Chunking** | whole article · by `##` heading · fixed ~200 tokens with 40 overlap | Big chunks dilute the match; small ones lose context |
| **Search** | BM25 · dense · hybrid | Matching words vs matching meaning |
| **Embedding model** (dense and hybrid) | an English-only small model (`BAAI/bge-small-en-v1.5`) · a multilingual small model | Whether non-English tickets can find English articles |
| **Reranker** | none · a local cross-encoder over the top 20 | A slower, more careful second pass over the shortlist |

That's 3 chunkings × 5 searches (BM25, plus dense and hybrid with each of the 2 models) × 2 reranker settings = **30 configurations**. All of them run locally in a few minutes.

- **BM25** is written by hand in about 50 lines, like the existing eval metrics, because it's the part worth understanding.
- **Dense search** uses [fastembed](https://github.com/qdrant/fastembed), which runs small embedding models locally on the CPU with ONNX, without PyTorch. It costs nothing and needs no API key.
  - The multilingual model is picked at build time from fastembed's supported list.
  - Check whether each model expects `query:` / `passage:` prefixes. Getting this wrong quietly hurts results, and it's a classic RAG mistake.
- **The reranker** is a cross-encoder, also run through fastembed. An embedding model turns the ticket and each chunk into vectors separately and compares them. A cross-encoder reads the ticket and one chunk *together* and scores how well they match. That's more accurate but far slower, so it only re-orders the top 20 results of the first search. A small English model (MiniLM trained on MS MARCO, or similar) is picked at build time from fastembed's supported list. Like the English embedding model, it may struggle with non-English tickets, and the report will show whether it does.
- **Hybrid** combines the BM25 and dense rankings with reciprocal rank fusion (RRF): each document scores `1/(60 + rank)` in each list, and the scores are added. It uses ranks rather than raw scores, so the two score scales never need to be made comparable.
- **The query is the raw ticket text,** injection text and all. Rewriting it with an LLM is a phase 2 experiment.
- **Scored by article.** A retriever returns chunks, but labels name articles. Each article takes the rank of its best chunk, and duplicates are dropped.

## 7. Metrics

Scored at article level, for k = 1, 3 and 5:

| Metric | Meaning |
|---|---|
| **Hit@k** | Share of tickets where at least one primary article is in the top k |
| **Recall@k** | Share of all primary articles found in the top k. Matters for multi-issue tickets |
| **MRR** | Average of 1 ÷ (rank of the first primary article). 1.0 means always first; 0.5 means usually second |
| **Related credit** | Hit@5 counting related articles too, as a softer secondary number |

Also reported:

- **By slice:** clear, ambiguous, multi_issue, angry, non_english, injection. This uses the existing tags, and non-English is the slice expected to separate the models.
- **No-answer tickets:** after the bug rule, only h21 has an empty `primary`, so phase 1 just reports what each configuration returns for it and with what score. Comparing scores between groups needs more no-answer tickets, which phase 2 adds.
- **Every miss:** ticket, expected article, what came first and its score. This is the retrieval equivalent of opening a failed trace.
- **Cost of running it:** time to build the index, query latency (p50) and index size.

## 8. Code and commands

```
kb/                                   help-center articles (Markdown)
data/retrieval_labels.jsonl           which articles each ticket needs
src/ticket_triage/retrieval/
    kb.py          load articles and front matter
    chunking.py    whole / by-heading / fixed-size
    bm25.py        Okapi BM25 by hand
    dense.py       Embedder protocol, fastembed implementation, cosine search with numpy
    hybrid.py      reciprocal rank fusion
    rerank.py      cross-encoder reranker over the top 20 chunks
    index.py       configurations, the retriever, shared indexes; vectors cached in .cache/
    evaluate.py    run configs, score, write the report, the CI gate
```

```powershell
uv run triage retrieve "I lost my phone and can't get past 2FA" --config whole/dense-en -k 5
```

```powershell
uv run triage retrieval-eval --dataset data/golden.jsonl
```

- `triage retrieve` prints the top k articles with scores and the matching chunk.
- `triage retrieval-eval` runs the full grid by default, or chosen configurations with `--config` (repeatable). `--dataset` is repeatable too, and several sets are scored together. It writes `results/retrieval/<dataset>.md` and `.json`, and with `--save-history` keeps a copy in `results/retrieval/history/`, like the triage eval.
- The scoring code lives in `retrieval/`, not `evals/`, because the paid triage eval in CI runs whenever `evals/**` changes.

## 9. Tests and CI

- **Unit tests use a fake embedder.** It maps text to fixed vectors, so `pytest` stays fast and needs no network or model download. They cover chunking edge cases, BM25 on a three-document toy corpus with hand-checked scores, RRF, article-level deduplication and each metric.
- **Data tests**, alongside `test_data_and_prompts.py`: every label points to an article that exists, every article's front matter is valid, and every ticket has a label line.
- **CI gate:** [`retrieval.yml`](.github/workflows/retrieval.yml) runs `triage retrieval-eval --gate` on PRs that touch `kb/`, the labels, the tickets, the retrieval code or dependencies. It needs no secrets, and the model files are cached between runs. It scores the default configuration on all 55 tickets and fails below Hit@5 0.87, Recall@5 0.82 or MRR 0.71. Those are the configuration's 2026-11-29 numbers minus about one ticket's worth (1/54 = 0.019), and they live in `retrieval/evaluate.py`. All 55 tickets, not just the held-out 25, because a regression check is about stability, and more tickets means less sensitivity to one article.

## 10. Hypotheses, written down before running

Write these down first, then check them. Being wrong is the useful part.

1. BM25 beats dense search on tickets with exact terms: "Error 500", "Okta", "VAT", "CSV".
2. BM25 and the English-only model both fail most of the non-English slice. The multilingual model fixes most of it.
3. Hybrid search is at least as good as the better of the two on every slice.
4. Whole-article chunks work for short articles, but the long pages (pricing, known issues) only get found reliably with heading chunks.
5. Most top-1 misses are the hard-negative pairs, and the right article is usually second.
6. Vague and sarcastic tickets (h21, h23) retrieve worst, worse than the injection tickets.
7. ~~No score threshold separates the no-answer tickets cleanly.~~ Moved to phase 2: after the bug rule only one no-answer ticket is left, too few to test it.
8. The reranker fixes most hard-negative top-1 misses on English tickets, but does little or harm on non-English ones.

**Your predictions (2026-11-28, before any retrieval code ran):** H1, H2, H3 and H5 hold; H4, H6 and H8 don't.

## 11. Cost

| Item | Cost |
|---|---|
| Retrieval eval, any number of runs | $0 (local models, no API calls) |
| Embedding models | $0, a one-time download of roughly 100–500 MB |
| Drafting the knowledge base | $0 in Claude Code; well under $1 through the API |
| Sonnet second-opinion labels | $2.51 for all 55 tickets (one run; reruns skip tickets already labelled) |
| Your time | Reviewing about 50 articles and 55 drafted labels, the biggest cost |

## 12. Decisions

| # | Decision | Why |
|---|---|---|
| R1 | Measure retrieval alone before generation | Otherwise a bad answer can't be blamed on either half |
| R2 | Labels written before any retriever runs | Retrieval results seen while labelling leak into the labels |
| R3 | BM25, RRF and metrics by hand; embeddings through fastembed | Hand-write the ideas; borrow only the trained model |
| R4 | numpy, not a vector database | About 300 vectors. A database would hide the mechanism and teach nothing at this size |
| R5 | No LangChain in phase 1 | The phase 4 port needs a hand-built baseline to compare against |
| R6 | English-only knowledge base | Makes cross-language retrieval a measured problem instead of an avoided one |
| R7 | Triage prompt unchanged | Keeps the triage eval comparable. Fernwork enters the prompt in phase 2 |
| R8 | Claude drafts labels; checked by a full review, a random sample, or Sonnet as a second opinion with you settling disputes (chosen) | Faster than labelling from scratch. The fresh-judgement rule and the `changed_in_review` count keep the review honest. A sample trades certainty for time, and its estimated error rate goes in the report. The second opinion needs no knowledge of the whole KB, which is how production teams usually work |
| R9 | Phase 2 compares RAG with the whole KB in the prompt | At about 14k tokens the KB fits in one prompt, so in production RAG would have to earn its place. We build it here to learn retrieval, and the comparison keeps that honest (§14) |

## 13. Questions (all resolved)

- **Q1. Resolved (2026-11-27):** the Fernwork story in PRODUCT.md is approved as written.
- **Q2. Resolved:** Claude drafts the retrieval labels and you review every line, with the safeguards in §5.
- **Q3. Resolved:** about 50 articles, the 49 planned in §4.
- **Q4. Resolved:** the reranker is part of the phase 1 grid (§6).

## 14. What phase 2 looks like

Now specified in full in [SPEC-generation.md](SPEC-generation.md). The outline below is what it started from.

Feed the chosen retriever's top articles into a new `triage/v4` prompt that names Fernwork:

- Replies may state a policy only if they cite a retrieved article.
- A code check confirms every citation was actually retrieved.
- A new "grounded" judge criterion is calibrated against hand labels.
- Test slices cover "no relevant article" and a knowledge-base article containing an injected instruction. The no-answer slice needs new tickets (at least 8–10, such as questions about products Fernwork doesn't make), since phase 1 has only h21, and it is where hypothesis 7 gets tested.

Phase 1's per-ticket retrieval results tell phase 2 which bad replies are retrieval's fault.

### The baseline RAG has to beat: the whole KB in the prompt

The whole knowledge base is about 9,500 words, roughly 13–15k tokens. That fits easily in one prompt, so a production team would ask whether retrieval is needed at all. Phase 2 answers that by running the same `triage/v4` prompt and the same eval two ways:

| Arm | What the prompt gets |
|---|---|
| **Whole KB** | Every article, in a fixed order, as a cached prefix |
| **RAG** | The chosen retriever's top-k articles for the ticket |

They're compared on the grounded criterion, citation validity, the triage gates, input tokens and cost per ticket (with and without caching), and latency. They're also compared on the slices where each arm should struggle: no-answer tickets and the injected-instruction article for whole KB, and retrieval misses from phase 1 for RAG.

Whatever wins gets written up. If RAG can't beat the whole KB, or match it for less money, the finding is that **at this size, retrieval isn't worth what it costs**. That's a real result, not a failure of the exercise. The reasons RAG would win anyway get named in the write-up: per-ticket cost at volume, latency, or answers getting worse when the prompt holds 49 articles that look alike.

## 15. Results (2026-11-29)

All 30 configurations, scored on the golden set (30 tickets), the held-out set (25), and all 55 together. Reports: [golden](results/retrieval/golden.md), [holdout](results/retrieval/holdout.md), [all 55](results/retrieval/golden+holdout.md). h21 has no primary article, so 54 tickets are scored. A full run takes about 3½ minutes on a laptop CPU, mostly the reranker, and costs nothing.

### The chosen configuration, and the honest number

Chosen on golden, before looking at holdout: **`fixed/hybrid-multi/rerank`**. That means fixed-size chunks, hybrid search with the multilingual model, and the reranker. It's the default in `config.py` and gated in CI.

| | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR |
|---|---|---|---|---|---|
| Golden (where it was chosen) | 0.63 | 0.93 | 0.93 | 0.88 | 0.77 |
| **Held-out (the honest number)** | **0.62** | **0.75** | **0.83** | **0.80** | **0.69** |
| All 55 | 0.63 | 0.85 | 0.89 | 0.85 | 0.74 |

**The golden winner dropped from first to 15th of 30 on holdout.** That's the winner's curse. With 30 tickets, one ticket moves Hit@k by 0.033, and most of the 30 configurations are within two or three tickets of each other, so picking the top of the golden table mostly picks noise. Holdout's winner was `whole/dense-en`, whole articles with the small English model and nothing else (MRR 0.83), which was mid-table on golden. On all 55 it's also first (0.77). Switching to it now would mean choosing with the held-out set, so the choice stays as made, and this paragraph is the record.

For phase 2 the number that matters most is **Recall@5**, because the top few articles go into the prompt and their order matters less. Every configuration in the top half is at 0.84–0.87 on all 55, within noise of each other.

### The hypotheses

| # | Hypothesis | You predicted | Result |
|---|---|---|---|
| H1 | BM25 beats dense on exact terms | holds | **Holds, weakly.** On the 6 exact-term tickets, `fixed/bm25` has the best MRR of any configuration (0.89). With whole articles, BM25 0.79 vs dense-en 0.72; with headings, a tie. Six tickets is thin. |
| H2 | BM25 and the English model fail non-English; multilingual fixes it | holds | **Half right.** BM25 finds 2 of 7 non-English tickets' articles in the top 3. The English model finds 5 of 7, so it doesn't "fail most". The multilingual model finds 7 of 7 with whole articles (MRR 0.93 vs 0.67), the largest clear effect in the whole grid. |
| H3 | Hybrid is never worse than the better of its parts | holds | **False.** In every pairing, hybrid is below the better part on 4 to 7 of 8 slices. Overall it beats both parts only with the multilingual model and smaller chunks. Its worst case is non-English, where BM25 returns noise and RRF lets that noise drag the dense ranking down (whole: hybrid-multi 0.64 vs dense-multi 0.93). RRF assumes both lists are worth listening to. |
| H4 | Long pages need heading chunks | fails | **Holds.** On the 7 tickets needing pricing or known issues, Hit@1 goes from 0.43 with whole articles to 1.00 with heading chunks, for dense-en, dense-multi and hybrid-en alike. But whole articles still win overall, so this is a slice effect, not a reason to switch. |
| H5 | Most top-1 misses are look-alike pairs, right article second | holds | **False.** Of 665 top-1 misses across all configurations, only 20 (3%) were the planned look-alike pairs. The right article was second in 40%. Misses come from elsewhere: generic target articles (below), other languages, and pairs nobody planned, such as export-csv vs known-issues. |
| H6 | Vague and sarcastic tickets retrieve worst | fails | **Fails, as you said.** h23 retrieves well (mean MRR 0.89 across configurations). The injection slice looks worst (0.42), but that's a label effect. Its two bad tickets, h15 and t028, are bug-rule tickets whose answer is the generic `reporting-a-bug`, and the other two injection tickets score 0.93 and 0.67. |
| H7 | No-answer threshold | (moved to phase 2) | Only h21 is left. The default configuration returns suspicious-sign-in-alerts, restoring-deleted-items and contact-support for "This service is terrible. Can't do anything." It always returns something. |
| H8 | Reranker fixes English look-alikes, harms non-English | fails | **Fails, as you said.** On English tickets it moves MRR by −0.04 to +0.07. Look-alike misses were too rare to test: it fixed 2 of 10. On non-English it hurts in 13 of 15 first stages, by up to −0.60 MRR. It's also the slowest part by far: +0.6 to 1.3 s per ticket on the CPU, against about 13 ms to embed a query. |

You got H1, H6 and H8 right and H2 half right. H3, H4 and H5 went against your predictions.

### What this taught

1. **A small dataset can't rank 30 configurations.** The honest procedure (choose on one set, report another) caught a winner that wasn't one. Next time, write the choice rule down before running, such as "the simplest configuration within one ticket of the best on golden". That rule would have picked `fixed/dense-en` (golden 0.74, holdout 0.76): simpler, faster, and better on the held-out set. But that is hindsight, which is why the rule has to come first.
2. **The language of the query mattered more than the search method.** The multilingual model was the one change with a large, clear effect. Everything else was within a few tickets.
3. **Hybrid search and reranking aren't free wins.** Both are standard advice, and both depend on their inputs. Hybrid needs both searches to be decent. A reranker trained on English web search queries doesn't know Portuguese support tickets.
4. **Generic articles are hard to retrieve.** Tickets whose answer is `reporting-a-bug` score MRR 0.43, against 0.74 for the rest. A specific bug description shares little with a page about how to report bugs. In phase 2 that article could be added whenever triage says "bug", without searching for it.
5. **Embedding models cut text off silently.** The multilingual model reads 128 tokens, so 46 of 49 whole articles are cut to about their first 100 words. It still did best on non-English tickets, and the report counts the cut-off chunks so it's visible.
6. **Measure latency carefully.** The first run's timings were wrong. Cached vectors made dense search look free, and whichever configuration ran first paid the reranker's cost for all of them. The report now times search with models cached and lists model time separately.
