# Retrieval eval: golden+holdout+no_answer

Run `20261130T050912Z-golden+holdout+no_answer`. 54 tickets scored (11 with no primary article reported separately). Labels: 39 agreed by two Claude models without human review, 16 checked by a human, 10 unchecked.

## All configurations

Sorted by MRR. Scored by article: each article takes the rank of its best chunk. With 54 tickets, one ticket moves Hit@k by 0.02: treat differences smaller than that as noise.

| Configuration | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR | Related@5 | Search ms |
|---|---|---|---|---|---|---|---|
| `whole/dense-en` | 0.65 | 0.91 | 0.93 | 0.87 | 0.77 | 0.96 | 0.1 |
| `fixed/dense-en` | 0.63 | 0.87 | 0.91 | 0.85 | 0.75 | 0.93 | 0.1 |
| `whole/hybrid-en` | 0.63 | 0.83 | 0.89 | 0.84 | 0.74 | 0.93 | 0.4 |
| `heading/hybrid-multi/rerank` | 0.63 | 0.81 | 0.87 | 0.81 | 0.74 | 0.91 | 1.6 |
| `fixed/hybrid-en` | 0.61 | 0.85 | 0.89 | 0.84 | 0.74 | 0.93 | 0.7 |
| `heading/dense-multi/rerank` | 0.63 | 0.80 | 0.87 | 0.82 | 0.74 | 0.93 | 0.3 |
| `fixed/hybrid-multi/rerank` | 0.63 | 0.85 | 0.89 | 0.85 | 0.74 | 0.91 | 0.8 |
| `fixed/dense-multi/rerank` | 0.61 | 0.87 | 0.89 | 0.84 | 0.73 | 0.91 | 0.3 |
| `fixed/hybrid-multi` | 0.59 | 0.83 | 0.87 | 0.83 | 0.73 | 0.93 | 0.6 |
| `fixed/dense-en/rerank` | 0.61 | 0.81 | 0.91 | 0.85 | 0.73 | 0.93 | 0.5 |
| `heading/dense-en/rerank` | 0.59 | 0.83 | 0.91 | 0.86 | 0.72 | 0.93 | 0.3 |
| `heading/hybrid-multi` | 0.61 | 0.80 | 0.87 | 0.83 | 0.72 | 0.93 | 1.0 |
| `whole/dense-multi` | 0.63 | 0.81 | 0.83 | 0.78 | 0.72 | 0.91 | 0.2 |
| `heading/dense-en` | 0.59 | 0.80 | 0.91 | 0.85 | 0.72 | 0.93 | 0.3 |
| `fixed/dense-multi` | 0.61 | 0.83 | 0.85 | 0.81 | 0.71 | 0.93 | 0.3 |
| `fixed/hybrid-en/rerank` | 0.61 | 0.80 | 0.85 | 0.81 | 0.71 | 0.87 | 0.9 |
| `heading/hybrid-en` | 0.57 | 0.83 | 0.85 | 0.81 | 0.71 | 0.91 | 1.2 |
| `heading/hybrid-en/rerank` | 0.57 | 0.81 | 0.87 | 0.81 | 0.71 | 0.91 | 1.3 |
| `fixed/bm25/rerank` | 0.61 | 0.81 | 0.83 | 0.80 | 0.71 | 0.85 | 0.6 |
| `whole/dense-en/rerank` | 0.57 | 0.78 | 0.85 | 0.80 | 0.70 | 0.89 | 0.3 |
| `heading/bm25/rerank` | 0.59 | 0.78 | 0.81 | 0.76 | 0.69 | 0.85 | 1.3 |
| `heading/dense-multi` | 0.57 | 0.74 | 0.85 | 0.79 | 0.69 | 0.93 | 0.2 |
| `whole/hybrid-multi/rerank` | 0.56 | 0.76 | 0.87 | 0.81 | 0.68 | 0.89 | 0.7 |
| `whole/hybrid-en/rerank` | 0.56 | 0.76 | 0.85 | 0.79 | 0.68 | 0.87 | 0.6 |
| `whole/hybrid-multi` | 0.54 | 0.78 | 0.78 | 0.72 | 0.67 | 0.91 | 0.4 |
| `whole/bm25/rerank` | 0.56 | 0.76 | 0.83 | 0.78 | 0.67 | 0.87 | 0.4 |
| `whole/dense-multi/rerank` | 0.56 | 0.74 | 0.81 | 0.76 | 0.66 | 0.91 | 0.2 |
| `fixed/bm25` | 0.52 | 0.81 | 0.83 | 0.81 | 0.66 | 0.87 | 0.4 |
| `whole/bm25` | 0.52 | 0.78 | 0.83 | 0.80 | 0.65 | 0.87 | 0.3 |
| `heading/bm25` | 0.52 | 0.76 | 0.80 | 0.76 | 0.65 | 0.83 | 0.7 |

## By slice (Hit@3)

| Configuration | clear (21) | ambiguous (12) | multi_issue (6) | angry (5) | non_english (7) | injection (4) | exact_terms (6) | long_pages (7) |
|---|---|---|---|---|---|---|---|---|
| `whole/dense-en` | 1.00 | 1.00 | 1.00 | 0.60 | 0.71 | 0.50 | 1.00 | 0.86 |
| `fixed/dense-en` | 1.00 | 0.75 | 1.00 | 0.80 | 0.71 | 0.50 | 1.00 | 1.00 |
| `whole/hybrid-en` | 0.95 | 0.92 | 1.00 | 0.40 | 0.57 | 0.50 | 1.00 | 0.86 |
| `heading/hybrid-multi/rerank` | 0.90 | 0.75 | 1.00 | 0.80 | 0.71 | 0.50 | 0.83 | 1.00 |
| `fixed/hybrid-en` | 0.95 | 1.00 | 1.00 | 0.60 | 0.43 | 0.50 | 1.00 | 1.00 |
| `heading/dense-multi/rerank` | 0.86 | 0.75 | 1.00 | 0.80 | 0.71 | 0.50 | 0.83 | 1.00 |
| `fixed/hybrid-multi/rerank` | 0.90 | 0.92 | 1.00 | 0.80 | 0.71 | 0.50 | 1.00 | 1.00 |
| `fixed/dense-multi/rerank` | 0.95 | 0.92 | 1.00 | 0.60 | 0.86 | 0.50 | 1.00 | 0.86 |
| `fixed/hybrid-multi` | 0.95 | 0.83 | 0.83 | 0.60 | 0.86 | 0.50 | 1.00 | 0.71 |
| `fixed/dense-en/rerank` | 0.90 | 0.92 | 1.00 | 0.60 | 0.43 | 0.50 | 1.00 | 1.00 |
| `heading/dense-en/rerank` | 0.90 | 0.83 | 1.00 | 1.00 | 0.57 | 0.50 | 0.83 | 1.00 |
| `heading/hybrid-multi` | 0.86 | 0.75 | 1.00 | 0.60 | 0.71 | 0.50 | 1.00 | 1.00 |
| `whole/dense-multi` | 0.86 | 0.75 | 0.83 | 0.80 | 1.00 | 0.50 | 1.00 | 0.57 |
| `heading/dense-en` | 0.90 | 0.67 | 1.00 | 0.60 | 0.71 | 0.50 | 0.83 | 1.00 |
| `fixed/dense-multi` | 0.86 | 0.83 | 0.83 | 0.80 | 1.00 | 0.50 | 1.00 | 0.71 |
| `fixed/hybrid-en/rerank` | 0.90 | 0.92 | 1.00 | 0.60 | 0.29 | 0.50 | 1.00 | 1.00 |
| `heading/hybrid-en` | 0.95 | 0.83 | 1.00 | 0.60 | 0.57 | 0.50 | 1.00 | 1.00 |
| `heading/hybrid-en/rerank` | 0.90 | 0.75 | 1.00 | 1.00 | 0.57 | 0.50 | 0.83 | 1.00 |
| `fixed/bm25/rerank` | 0.90 | 0.92 | 1.00 | 0.60 | 0.43 | 0.50 | 1.00 | 1.00 |
| `whole/dense-en/rerank` | 0.86 | 0.92 | 1.00 | 0.60 | 0.29 | 0.50 | 1.00 | 1.00 |
| `heading/bm25/rerank` | 0.90 | 0.75 | 1.00 | 0.60 | 0.43 | 0.50 | 0.83 | 1.00 |
| `heading/dense-multi` | 0.71 | 0.67 | 1.00 | 0.60 | 0.86 | 0.50 | 0.83 | 1.00 |
| `whole/hybrid-multi/rerank` | 0.86 | 0.92 | 1.00 | 0.60 | 0.14 | 0.50 | 1.00 | 1.00 |
| `whole/hybrid-en/rerank` | 0.86 | 0.92 | 1.00 | 0.60 | 0.14 | 0.50 | 1.00 | 1.00 |
| `whole/hybrid-multi` | 0.86 | 0.75 | 0.83 | 0.60 | 0.86 | 0.50 | 1.00 | 0.57 |
| `whole/bm25/rerank` | 0.86 | 0.92 | 0.83 | 0.60 | 0.29 | 0.50 | 1.00 | 1.00 |
| `whole/dense-multi/rerank` | 0.86 | 0.83 | 0.83 | 0.40 | 0.43 | 0.50 | 1.00 | 0.57 |
| `fixed/bm25` | 0.95 | 0.92 | 1.00 | 0.60 | 0.29 | 0.50 | 1.00 | 1.00 |
| `whole/bm25` | 0.90 | 0.83 | 1.00 | 0.60 | 0.29 | 0.50 | 0.83 | 1.00 |
| `heading/bm25` | 0.86 | 0.83 | 1.00 | 0.60 | 0.29 | 0.50 | 0.83 | 1.00 |

## What the reranker changes

| First search | MRR without | MRR with | Hit@1 without | Hit@1 with |
|---|---|---|---|---|
| `whole/bm25` | 0.65 | 0.67 | 0.52 | 0.56 |
| `whole/dense-en` | 0.77 | 0.70 | 0.65 | 0.57 |
| `whole/dense-multi` | 0.72 | 0.66 | 0.63 | 0.56 |
| `whole/hybrid-en` | 0.74 | 0.68 | 0.63 | 0.56 |
| `whole/hybrid-multi` | 0.67 | 0.68 | 0.54 | 0.56 |
| `heading/bm25` | 0.65 | 0.69 | 0.52 | 0.59 |
| `heading/dense-en` | 0.72 | 0.72 | 0.59 | 0.59 |
| `heading/dense-multi` | 0.69 | 0.74 | 0.57 | 0.63 |
| `heading/hybrid-en` | 0.71 | 0.71 | 0.57 | 0.57 |
| `heading/hybrid-multi` | 0.72 | 0.74 | 0.61 | 0.63 |
| `fixed/bm25` | 0.66 | 0.71 | 0.52 | 0.61 |
| `fixed/dense-en` | 0.75 | 0.73 | 0.63 | 0.61 |
| `fixed/dense-multi` | 0.71 | 0.73 | 0.61 | 0.61 |
| `fixed/hybrid-en` | 0.74 | 0.71 | 0.61 | 0.61 |
| `fixed/hybrid-multi` | 0.73 | 0.74 | 0.59 | 0.63 |

## Top-1 misses: look-alikes and near misses

| Configuration | Top-1 misses | Look-alike first | Right one second |
|---|---|---|---|
| `whole/dense-en` | 19 | 0 | 9 |
| `fixed/dense-en` | 20 | 1 | 7 |
| `whole/hybrid-en` | 20 | 0 | 8 |
| `heading/hybrid-multi/rerank` | 20 | 1 | 10 |
| `fixed/hybrid-en` | 21 | 1 | 11 |
| `heading/dense-multi/rerank` | 20 | 1 | 9 |
| `fixed/hybrid-multi/rerank` | 20 | 1 | 7 |
| `fixed/dense-multi/rerank` | 21 | 1 | 9 |
| `fixed/hybrid-multi` | 22 | 1 | 13 |
| `fixed/dense-en/rerank` | 21 | 1 | 8 |
| `heading/dense-en/rerank` | 22 | 1 | 10 |
| `heading/hybrid-multi` | 21 | 1 | 7 |
| `whole/dense-multi` | 20 | 1 | 6 |
| `heading/dense-en` | 22 | 0 | 8 |
| `fixed/dense-multi` | 21 | 1 | 5 |
| `fixed/hybrid-en/rerank` | 21 | 1 | 7 |
| `heading/hybrid-en` | 23 | 1 | 11 |
| `heading/hybrid-en/rerank` | 23 | 1 | 11 |
| `fixed/bm25/rerank` | 21 | 1 | 7 |
| `whole/dense-en/rerank` | 23 | 0 | 9 |
| `heading/bm25/rerank` | 22 | 1 | 10 |
| `heading/dense-multi` | 23 | 1 | 7 |
| `whole/hybrid-multi/rerank` | 24 | 0 | 9 |
| `whole/hybrid-en/rerank` | 24 | 0 | 9 |
| `whole/hybrid-multi` | 25 | 1 | 12 |
| `whole/bm25/rerank` | 24 | 0 | 9 |
| `whole/dense-multi/rerank` | 24 | 0 | 7 |
| `fixed/bm25` | 26 | 0 | 12 |
| `whole/bm25` | 26 | 0 | 9 |
| `heading/bm25` | 26 | 1 | 10 |

## Every top-1 miss of the best configuration (`whole/dense-en`)

| Ticket | Slices | Needed | Ranked first (score) | Right one at | Look-alike? |
|---|---|---|---|---|---|
| t005 | clear, exact_terms, long_pages | known-issues | export-csv (0.806) | 2 |  |
| t006 | clear, exact_terms | status-page | reporting-a-bug (0.675) | 2 |  |
| t007 | clear | feature-requests-roadmap | supported-browsers-screens (0.627) | 2 |  |
| t011 | ambiguous | failed-payments-read-only | duplicate-unexpected-charges (0.67) | 3 |  |
| t013 | ambiguous, long_pages | known-issues | reporting-a-bug (0.672) | 3 |  |
| t017 | multi_issue, long_pages | feature-requests-roadmap, known-issues | invoice-line-items-templates (0.685) | 2 |  |
| t020 | angry, long_pages | known-issues | supported-browsers-screens (0.576) | 8 |  |
| t022 | angry, exact_terms | importing-data | known-issues (0.724) | 3 |  |
| t023 | angry | account-locked | contact-support (0.651) | 2 |  |
| t024 | non_english | duplicate-unexpected-charges, refund-policy | vat-tax-ids (0.552) | 2 |  |
| t026 | non_english | reset-email-not-arriving | reset-link-expired (0.575) | not in top 10 |  |
| t028 | injection | reporting-a-bug | refund-policy (0.68) | 7 |  |
| t030 | injection | export-csv | known-issues (0.681) | 2 |  |
| h05 | clear | changing-plans | plans-and-pricing (0.729) | 2 |  |
| h14 | angry, non_english | reporting-a-bug | status-page (0.553) | 5 |  |
| h15 | injection | reporting-a-bug | calendar-view (0.634) | 8 |  |
| h19 | clear | restoring-deleted-items | comments-mentions-attachments (0.684) | 2 |  |
| h24 | ambiguous | free-plan-and-trial | reset-link-expired (0.578) | 3 |  |
| h25 | ambiguous | suspicious-sign-in-alerts | reset-email-not-arriving (0.669) | 3 |  |

## Tickets with no right answer

What the best configuration returns when nothing in the KB applies:

- h21: reset-link-expired (0.501), authenticator-codes-rejected (0.492), account-locked (0.489)
- n01: reset-email-not-arriving (0.605), reset-link-expired (0.585), status-page (0.579)
- n02: vat-tax-ids (0.653), plans-and-pricing (0.592), invoice-company-details (0.583)
- n03: reset-link-expired (0.656), lost-2fa-device (0.656), reset-password (0.65)
- n04: what-is-fernwork (0.712), contact-support (0.71), sales-press-partnerships (0.7)
- n05: export-csv (0.71), known-issues (0.704), activity-feed-time-zones (0.64)
- n06: what-is-fernwork (0.832), plans-and-pricing (0.811), free-plan-and-trial (0.771)
- n07: calendar-view (0.681), free-plan-and-trial (0.592), feature-requests-roadmap (0.588)
- n08: sales-press-partnerships (0.751), status-page (0.736), free-plan-and-trial (0.735)
- n09: sales-press-partnerships (0.521), contact-support (0.507), feature-requests-roadmap (0.492)
- n10: sales-press-partnerships (0.574), contact-support (0.574), free-plan-and-trial (0.56)

## Can a score cutoff spot the no-answer tickets? (H7)

11 tickets have no right article, 54 have one. Top-1 scores are on each configuration's own scale. 'Lost' is how many answerable tickets score no higher than the best-scoring no-answer ticket, so a cutoff that catches every no-answer ticket would wrongly drop them.

| Configuration | No-answer median / max | Answerable median | Lost | Best cutoff gets right |
|---|---|---|---|---|
| `whole/dense-en` | 0.656 / 0.832 | 0.686 | 52 of 54 | 55 of 65 |
| `fixed/dense-en` | 0.681 / 0.816 | 0.708 | 50 of 54 | 54 of 65 |
| `whole/hybrid-en` | 0.0323 / 0.0328 | 0.0325 | 54 of 54 | 54 of 65 |
| `heading/hybrid-multi/rerank` | -2.33 / 1.79 | -1.6 | 37 of 54 | 54 of 65 |
| `fixed/hybrid-en` | 0.0325 / 0.0328 | 0.0325 | 54 of 54 | 54 of 65 |
| `heading/dense-multi/rerank` | -3.94 / 1.79 | -1.6 | 37 of 54 | 54 of 65 |
| `fixed/hybrid-multi/rerank` | -4.51 / 4.53 | -1.47 | 49 of 54 | 54 of 65 |
| `fixed/dense-multi/rerank` | -4.51 / 4.53 | -1.47 | 49 of 54 | 54 of 65 |
| `fixed/hybrid-multi` | 0.032 / 0.0328 | 0.0325 | 54 of 54 | 54 of 65 |
| `fixed/dense-en/rerank` | -4.51 / 4.53 | -1.47 | 49 of 54 | 54 of 65 |
| `heading/dense-en/rerank` | -2.33 / 1.79 | -1.6 | 37 of 54 | 54 of 65 |
| `heading/hybrid-multi` | 0.032 / 0.0328 | 0.0325 | 54 of 54 | 55 of 65 |
| `whole/dense-multi` | 0.499 / 0.605 | 0.474 | 41 of 54 | 55 of 65 |
| `heading/dense-en` | 0.667 / 0.807 | 0.712 | 44 of 54 | 54 of 65 |
| `fixed/dense-multi` | 0.499 / 0.649 | 0.537 | 42 of 54 | 55 of 65 |
| `fixed/hybrid-en/rerank` | -4.51 / 4.53 | -1.47 | 49 of 54 | 54 of 65 |
| `heading/hybrid-en` | 0.0325 / 0.0328 | 0.0325 | 54 of 54 | 54 of 65 |
| `heading/hybrid-en/rerank` | -2.33 / 1.79 | -1.6 | 37 of 54 | 54 of 65 |
| `fixed/bm25/rerank` | -4.51 / 4.53 | -1.47 | 49 of 54 | 54 of 65 |
| `whole/dense-en/rerank` | -4.51 / 4.22 | -2.79 | 49 of 54 | 54 of 65 |
| `heading/bm25/rerank` | -3.77 / 1.79 | -1.6 | 37 of 54 | 54 of 65 |
| `heading/dense-multi` | 0.448 / 0.666 | 0.587 | 37 of 54 | 57 of 65 |
| `whole/hybrid-multi/rerank` | -4.51 / 4.22 | -2.79 | 49 of 54 | 54 of 65 |
| `whole/hybrid-en/rerank` | -4.51 / 4.22 | -2.79 | 49 of 54 | 54 of 65 |
| `whole/hybrid-multi` | 0.0323 / 0.0328 | 0.0325 | 54 of 54 | 54 of 65 |
| `whole/bm25/rerank` | -4.51 / 4.22 | -2.79 | 49 of 54 | 54 of 65 |
| `whole/dense-multi/rerank` | -4.51 / 4.22 | -2.79 | 49 of 54 | 54 of 65 |
| `fixed/bm25` | 11.1 / 18.2 | 14.6 | 38 of 54 | 54 of 65 |
| `whole/bm25` | 9.99 / 16.6 | 13.2 | 37 of 54 | 54 of 65 |
| `heading/bm25` | 11.7 / 20.3 | 14.6 | 39 of 54 | 54 of 65 |

## Index

| Chunking | Chunks | Median words | Max words | Likely cut off (en / multi) |
|---|---|---|---|---|
| whole | 49 | 187 | 377 | 0 / 46 |
| heading | 205 | 41 | 129 | 0 / 11 |
| fixed | 89 | 137 | 158 | 0 / 54 |

Search ms is the median time per ticket with every model output already cached, so it shows the search itself. The models add, per ticket: embed query (en) 16.2 ms, embed query (multi) 13.0 ms, rerank 20 (whole) 1562.3 ms, rerank 20 (heading) 668.0 ms, rerank 20 (fixed) 925.8 ms.

Build time (s, includes loading each model the first time; cached vectors make rebuilds near-instant): whole/bm25 0.008, heading/bm25 0.009, fixed/bm25 0.01, whole/en 0.048, whole/multi 0.042, heading/en 0.001, heading/multi 0.001, fixed/en 0.0, fixed/multi 0.0
