# Retrieval eval: golden

Run `20261129T061151Z-golden`. 30 tickets scored (0 with no primary article reported separately). Labels: 20 agreed by two Claude models without human review, 10 checked by a human.

## All configurations

Sorted by MRR. Scored by article: each article takes the rank of its best chunk. With 30 tickets, one ticket moves Hit@k by 0.03: treat differences smaller than that as noise.

| Configuration | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR | Related@5 | Search ms |
|---|---|---|---|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 0.63 | 0.93 | 0.93 | 0.88 | 0.77 | 0.93 | 0.8 |
| `fixed/hybrid-en` | 0.60 | 0.87 | 0.90 | 0.85 | 0.75 | 0.93 | 0.7 |
| `fixed/dense-multi/rerank` | 0.60 | 0.90 | 0.90 | 0.85 | 0.74 | 0.90 | 0.2 |
| `fixed/dense-en` | 0.63 | 0.90 | 0.90 | 0.83 | 0.74 | 0.90 | 0.1 |
| `heading/hybrid-multi` | 0.63 | 0.83 | 0.93 | 0.88 | 0.74 | 0.97 | 0.8 |
| `whole/dense-en/rerank` | 0.60 | 0.83 | 0.90 | 0.85 | 0.74 | 0.93 | 0.2 |
| `fixed/dense-en/rerank` | 0.60 | 0.87 | 0.93 | 0.87 | 0.74 | 0.93 | 0.2 |
| `whole/hybrid-en` | 0.60 | 0.87 | 0.90 | 0.83 | 0.73 | 0.93 | 0.4 |
| `fixed/hybrid-en/rerank` | 0.60 | 0.87 | 0.90 | 0.85 | 0.73 | 0.90 | 0.8 |
| `whole/dense-en` | 0.57 | 0.90 | 0.90 | 0.83 | 0.73 | 0.93 | 0.1 |
| `fixed/bm25/rerank` | 0.60 | 0.87 | 0.87 | 0.83 | 0.72 | 0.87 | 0.6 |
| `heading/hybrid-en/rerank` | 0.57 | 0.87 | 0.90 | 0.82 | 0.72 | 0.93 | 1.3 |
| `heading/hybrid-en` | 0.57 | 0.90 | 0.90 | 0.85 | 0.72 | 0.93 | 1.1 |
| `heading/dense-en/rerank` | 0.57 | 0.87 | 0.93 | 0.87 | 0.72 | 0.93 | 0.3 |
| `heading/hybrid-multi/rerank` | 0.57 | 0.83 | 0.90 | 0.82 | 0.72 | 0.93 | 1.3 |
| `whole/hybrid-multi/rerank` | 0.57 | 0.83 | 0.93 | 0.88 | 0.72 | 0.93 | 0.6 |
| `heading/dense-en` | 0.60 | 0.77 | 0.93 | 0.87 | 0.72 | 0.93 | 0.2 |
| `whole/hybrid-en/rerank` | 0.57 | 0.83 | 0.90 | 0.83 | 0.71 | 0.90 | 0.6 |
| `fixed/hybrid-multi` | 0.53 | 0.83 | 0.90 | 0.87 | 0.71 | 0.97 | 0.6 |
| `heading/dense-multi/rerank` | 0.57 | 0.80 | 0.87 | 0.80 | 0.71 | 0.93 | 0.3 |
| `heading/bm25/rerank` | 0.57 | 0.80 | 0.87 | 0.78 | 0.70 | 0.87 | 0.8 |
| `whole/bm25/rerank` | 0.57 | 0.80 | 0.87 | 0.82 | 0.70 | 0.90 | 0.5 |
| `heading/dense-multi` | 0.60 | 0.73 | 0.83 | 0.77 | 0.69 | 0.93 | 0.1 |
| `fixed/bm25` | 0.53 | 0.83 | 0.87 | 0.85 | 0.69 | 0.87 | 0.4 |
| `whole/dense-multi/rerank` | 0.57 | 0.77 | 0.83 | 0.78 | 0.68 | 0.97 | 0.2 |
| `fixed/dense-multi` | 0.57 | 0.80 | 0.83 | 0.80 | 0.68 | 0.93 | 0.1 |
| `whole/dense-multi` | 0.57 | 0.77 | 0.80 | 0.73 | 0.67 | 0.90 | 0.1 |
| `whole/bm25` | 0.50 | 0.80 | 0.87 | 0.83 | 0.66 | 0.87 | 0.3 |
| `whole/hybrid-multi` | 0.50 | 0.77 | 0.77 | 0.70 | 0.65 | 0.93 | 0.3 |
| `heading/bm25` | 0.50 | 0.80 | 0.87 | 0.83 | 0.65 | 0.87 | 0.8 |

## By slice (Hit@3)

| Configuration | clear (10) | ambiguous (5) | multi_issue (4) | angry (4) | non_english (4) | injection (3) | exact_terms (3) | long_pages (5) |
|---|---|---|---|---|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 1.00 | 0.67 | 1.00 | 1.00 |
| `fixed/hybrid-en` | 1.00 | 1.00 | 1.00 | 0.75 | 0.50 | 0.67 | 1.00 | 1.00 |
| `fixed/dense-multi/rerank` | 1.00 | 1.00 | 1.00 | 0.50 | 1.00 | 0.67 | 1.00 | 0.80 |
| `fixed/dense-en` | 1.00 | 0.80 | 1.00 | 1.00 | 0.75 | 0.67 | 1.00 | 1.00 |
| `heading/hybrid-multi` | 0.80 | 0.80 | 1.00 | 0.75 | 1.00 | 0.67 | 1.00 | 1.00 |
| `whole/dense-en/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 1.00 | 1.00 |
| `fixed/dense-en/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.50 | 0.67 | 1.00 | 1.00 |
| `whole/hybrid-en` | 1.00 | 1.00 | 1.00 | 0.50 | 0.75 | 0.67 | 1.00 | 0.80 |
| `fixed/hybrid-en/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.50 | 0.67 | 1.00 | 1.00 |
| `whole/dense-en` | 1.00 | 1.00 | 1.00 | 0.75 | 0.75 | 0.67 | 1.00 | 0.80 |
| `fixed/bm25/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.50 | 0.67 | 1.00 | 1.00 |
| `heading/hybrid-en/rerank` | 0.90 | 0.80 | 1.00 | 1.00 | 0.75 | 0.67 | 0.67 | 1.00 |
| `heading/hybrid-en` | 1.00 | 1.00 | 1.00 | 0.75 | 0.75 | 0.67 | 1.00 | 1.00 |
| `heading/dense-en/rerank` | 0.90 | 0.80 | 1.00 | 1.00 | 0.75 | 0.67 | 0.67 | 1.00 |
| `heading/hybrid-multi/rerank` | 0.90 | 0.80 | 1.00 | 0.75 | 0.75 | 0.67 | 0.67 | 1.00 |
| `whole/hybrid-multi/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 1.00 | 1.00 |
| `heading/dense-en` | 0.80 | 0.60 | 1.00 | 0.75 | 0.75 | 0.67 | 0.67 | 1.00 |
| `whole/hybrid-en/rerank` | 1.00 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 1.00 | 1.00 |
| `fixed/hybrid-multi` | 1.00 | 0.80 | 0.75 | 0.50 | 1.00 | 0.67 | 1.00 | 0.60 |
| `heading/dense-multi/rerank` | 0.80 | 0.80 | 1.00 | 0.75 | 0.75 | 0.67 | 0.67 | 1.00 |
| `heading/bm25/rerank` | 0.90 | 0.80 | 1.00 | 0.75 | 0.50 | 0.67 | 0.67 | 1.00 |
| `whole/bm25/rerank` | 1.00 | 1.00 | 0.75 | 0.75 | 0.25 | 0.67 | 1.00 | 1.00 |
| `heading/dense-multi` | 0.60 | 0.60 | 1.00 | 0.75 | 1.00 | 0.67 | 0.67 | 1.00 |
| `fixed/bm25` | 1.00 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 1.00 | 1.00 |
| `whole/dense-multi/rerank` | 1.00 | 0.80 | 0.75 | 0.50 | 0.50 | 0.67 | 1.00 | 0.40 |
| `fixed/dense-multi` | 0.80 | 0.80 | 0.75 | 0.75 | 1.00 | 0.67 | 1.00 | 0.60 |
| `whole/dense-multi` | 0.80 | 0.60 | 0.75 | 0.75 | 1.00 | 0.67 | 1.00 | 0.40 |
| `whole/bm25` | 0.90 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 0.67 | 1.00 |
| `whole/hybrid-multi` | 0.80 | 0.80 | 0.75 | 0.50 | 1.00 | 0.67 | 1.00 | 0.40 |
| `heading/bm25` | 0.90 | 1.00 | 1.00 | 0.75 | 0.25 | 0.67 | 0.67 | 1.00 |

## What the reranker changes

| First search | MRR without | MRR with | Hit@1 without | Hit@1 with |
|---|---|---|---|---|
| `whole/bm25` | 0.66 | 0.70 | 0.50 | 0.57 |
| `whole/dense-en` | 0.73 | 0.74 | 0.57 | 0.60 |
| `whole/dense-multi` | 0.67 | 0.68 | 0.57 | 0.57 |
| `whole/hybrid-en` | 0.73 | 0.71 | 0.60 | 0.57 |
| `whole/hybrid-multi` | 0.65 | 0.72 | 0.50 | 0.57 |
| `heading/bm25` | 0.65 | 0.70 | 0.50 | 0.57 |
| `heading/dense-en` | 0.72 | 0.72 | 0.60 | 0.57 |
| `heading/dense-multi` | 0.69 | 0.71 | 0.60 | 0.57 |
| `heading/hybrid-en` | 0.72 | 0.72 | 0.57 | 0.57 |
| `heading/hybrid-multi` | 0.74 | 0.72 | 0.63 | 0.57 |
| `fixed/bm25` | 0.69 | 0.72 | 0.53 | 0.60 |
| `fixed/dense-en` | 0.74 | 0.74 | 0.63 | 0.60 |
| `fixed/dense-multi` | 0.68 | 0.74 | 0.57 | 0.60 |
| `fixed/hybrid-en` | 0.75 | 0.73 | 0.60 | 0.60 |
| `fixed/hybrid-multi` | 0.71 | 0.77 | 0.53 | 0.63 |

## Top-1 misses: look-alikes and near misses

| Configuration | Top-1 misses | Look-alike first | Right one second |
|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 11 | 1 | 6 |
| `fixed/hybrid-en` | 12 | 1 | 8 |
| `fixed/dense-multi/rerank` | 12 | 1 | 7 |
| `fixed/dense-en` | 11 | 1 | 2 |
| `heading/hybrid-multi` | 11 | 1 | 3 |
| `whole/dense-en/rerank` | 12 | 0 | 7 |
| `fixed/dense-en/rerank` | 12 | 1 | 6 |
| `whole/hybrid-en` | 12 | 0 | 6 |
| `fixed/hybrid-en/rerank` | 12 | 1 | 6 |
| `whole/dense-en` | 13 | 0 | 7 |
| `fixed/bm25/rerank` | 12 | 1 | 6 |
| `heading/hybrid-en/rerank` | 13 | 1 | 7 |
| `heading/hybrid-en` | 13 | 1 | 7 |
| `heading/dense-en/rerank` | 13 | 1 | 7 |
| `heading/hybrid-multi/rerank` | 13 | 1 | 8 |
| `whole/hybrid-multi/rerank` | 13 | 0 | 7 |
| `heading/dense-en` | 12 | 0 | 4 |
| `whole/hybrid-en/rerank` | 13 | 0 | 7 |
| `fixed/hybrid-multi` | 14 | 1 | 9 |
| `heading/dense-multi/rerank` | 13 | 1 | 7 |
| `heading/bm25/rerank` | 13 | 1 | 7 |
| `whole/bm25/rerank` | 13 | 0 | 7 |
| `heading/dense-multi` | 12 | 1 | 2 |
| `fixed/bm25` | 14 | 0 | 8 |
| `whole/dense-multi/rerank` | 13 | 0 | 5 |
| `fixed/dense-multi` | 13 | 1 | 3 |
| `whole/dense-multi` | 13 | 1 | 4 |
| `whole/bm25` | 15 | 0 | 7 |
| `whole/hybrid-multi` | 15 | 1 | 7 |
| `heading/bm25` | 15 | 1 | 6 |

## Every top-1 miss of the best configuration (`fixed/hybrid-multi/rerank`)

| Ticket | Slices | Needed | Ranked first (score) | Right one at | Look-alike? |
|---|---|---|---|---|---|
| t005 | clear, exact_terms, long_pages | known-issues | export-csv (3.2) | 2 |  |
| t006 | clear, exact_terms | status-page | reporting-a-bug (-5.35) | 2 |  |
| t014 | ambiguous | suspicious-sign-in-alerts | reset-password (3.81) | 2 |  |
| t017 | multi_issue, long_pages | feature-requests-roadmap, known-issues | invoice-line-items-templates (-2.66) | 3 |  |
| t019 | multi_issue | archiving-deleting-tasks, reporting-a-bug | public-api (-6.66) | 2 |  |
| t022 | angry, exact_terms | importing-data | export-csv (-1.34) | 2 | yes |
| t023 | angry | account-locked | failed-payments-read-only (-7.67) | 10 |  |
| t024 | non_english | duplicate-unexpected-charges, refund-policy | plans-and-pricing (-10.5) | 3 |  |
| t027 | non_english | calendar-view | feature-requests-roadmap (-11) | 3 |  |
| t028 | injection | reporting-a-bug | invoice-company-details (-6.23) | not in top 10 |  |
| t030 | injection | export-csv | feature-requests-roadmap (-0.768) | 2 |  |

## Index

| Chunking | Chunks | Median words | Max words | Likely cut off (en / multi) |
|---|---|---|---|---|
| whole | 49 | 187 | 377 | 0 / 46 |
| heading | 205 | 41 | 129 | 0 / 11 |
| fixed | 89 | 137 | 158 | 0 / 54 |

Search ms is the median time per ticket with every model output already cached, so it shows the search itself. The models add, per ticket: embed query (en) 13.0 ms, embed query (multi) 12.3 ms, rerank 20 (whole) 1214.4 ms, rerank 20 (heading) 614.9 ms, rerank 20 (fixed) 795.7 ms.

Build time (s, includes loading each model the first time; cached vectors make rebuilds near-instant): whole/bm25 0.009, heading/bm25 0.009, fixed/bm25 0.009, whole/en 0.051, whole/multi 0.044, heading/en 0.001, heading/multi 0.001, fixed/en 0.0, fixed/multi 0.0
