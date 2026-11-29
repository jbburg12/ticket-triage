# Retrieval eval: holdout

Run `20261129T061430Z-holdout`. 24 tickets scored (1 with no primary article reported separately). Labels: 19 agreed by two Claude models without human review, 6 checked by a human.

## All configurations

Sorted by MRR. Scored by article: each article takes the rank of its best chunk. With 24 tickets, one ticket moves Hit@k by 0.04: treat differences smaller than that as noise.

| Configuration | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR | Related@5 | Search ms |
|---|---|---|---|---|---|---|---|
| `whole/dense-en` | 0.75 | 0.92 | 0.96 | 0.92 | 0.83 | 1.00 | 0.1 |
| `whole/dense-multi` | 0.71 | 0.88 | 0.88 | 0.85 | 0.78 | 0.92 | 0.1 |
| `heading/dense-multi/rerank` | 0.71 | 0.79 | 0.88 | 0.84 | 0.77 | 0.92 | 0.3 |
| `fixed/dense-en` | 0.62 | 0.83 | 0.92 | 0.87 | 0.76 | 0.96 | 0.1 |
| `heading/hybrid-multi/rerank` | 0.71 | 0.79 | 0.83 | 0.80 | 0.76 | 0.88 | 1.1 |
| `fixed/hybrid-multi` | 0.67 | 0.83 | 0.83 | 0.78 | 0.76 | 0.88 | 0.6 |
| `fixed/dense-multi` | 0.67 | 0.88 | 0.88 | 0.83 | 0.76 | 0.92 | 0.1 |
| `whole/hybrid-en` | 0.67 | 0.79 | 0.88 | 0.84 | 0.74 | 0.92 | 0.3 |
| `heading/dense-en/rerank` | 0.62 | 0.79 | 0.88 | 0.85 | 0.73 | 0.92 | 0.3 |
| `fixed/hybrid-en` | 0.62 | 0.83 | 0.88 | 0.83 | 0.72 | 0.92 | 0.7 |
| `fixed/dense-en/rerank` | 0.62 | 0.75 | 0.88 | 0.84 | 0.72 | 0.92 | 0.3 |
| `fixed/dense-multi/rerank` | 0.62 | 0.83 | 0.88 | 0.83 | 0.72 | 0.92 | 0.3 |
| `heading/dense-en` | 0.58 | 0.83 | 0.88 | 0.83 | 0.72 | 0.92 | 0.2 |
| `whole/hybrid-multi` | 0.58 | 0.79 | 0.79 | 0.74 | 0.70 | 0.88 | 0.4 |
| `fixed/hybrid-multi/rerank` | 0.62 | 0.75 | 0.83 | 0.80 | 0.69 | 0.88 | 0.8 |
| `heading/hybrid-en` | 0.58 | 0.75 | 0.79 | 0.76 | 0.69 | 0.88 | 1.1 |
| `heading/bm25/rerank` | 0.62 | 0.75 | 0.75 | 0.73 | 0.69 | 0.83 | 0.7 |
| `heading/hybrid-multi` | 0.58 | 0.75 | 0.79 | 0.76 | 0.69 | 0.88 | 1.0 |
| `heading/hybrid-en/rerank` | 0.58 | 0.75 | 0.83 | 0.80 | 0.69 | 0.88 | 1.0 |
| `fixed/bm25/rerank` | 0.62 | 0.75 | 0.79 | 0.76 | 0.68 | 0.83 | 0.6 |
| `fixed/hybrid-en/rerank` | 0.62 | 0.71 | 0.79 | 0.77 | 0.68 | 0.83 | 0.9 |
| `heading/dense-multi` | 0.54 | 0.75 | 0.88 | 0.83 | 0.68 | 0.92 | 0.2 |
| `whole/dense-en/rerank` | 0.54 | 0.71 | 0.79 | 0.74 | 0.65 | 0.83 | 0.2 |
| `whole/dense-multi/rerank` | 0.54 | 0.71 | 0.79 | 0.73 | 0.65 | 0.83 | 0.2 |
| `whole/bm25` | 0.54 | 0.75 | 0.79 | 0.76 | 0.64 | 0.88 | 0.3 |
| `whole/hybrid-en/rerank` | 0.54 | 0.67 | 0.79 | 0.73 | 0.64 | 0.83 | 0.6 |
| `whole/hybrid-multi/rerank` | 0.54 | 0.67 | 0.79 | 0.73 | 0.64 | 0.83 | 0.6 |
| `heading/bm25` | 0.54 | 0.71 | 0.71 | 0.66 | 0.64 | 0.79 | 0.7 |
| `whole/bm25/rerank` | 0.54 | 0.71 | 0.79 | 0.73 | 0.63 | 0.83 | 0.4 |
| `fixed/bm25` | 0.50 | 0.79 | 0.79 | 0.77 | 0.63 | 0.88 | 0.4 |

## By slice (Hit@3)

| Configuration | clear (11) | ambiguous (7) | multi_issue (2) | angry (1) | non_english (3) | injection (1) | exact_terms (3) | long_pages (2) |
|---|---|---|---|---|---|---|---|---|
| `whole/dense-en` | 1.00 | 1.00 | 1.00 | 0.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `whole/dense-multi` | 0.91 | 0.86 | 1.00 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 |
| `heading/dense-multi/rerank` | 0.91 | 0.71 | 1.00 | 1.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `fixed/dense-en` | 1.00 | 0.71 | 1.00 | 0.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `heading/hybrid-multi/rerank` | 0.91 | 0.71 | 1.00 | 1.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `fixed/hybrid-multi` | 0.91 | 0.86 | 1.00 | 1.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `fixed/dense-multi` | 0.91 | 0.86 | 1.00 | 1.00 | 1.00 | 0.00 | 1.00 | 1.00 |
| `whole/hybrid-en` | 0.91 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `heading/dense-en/rerank` | 0.91 | 0.86 | 1.00 | 1.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/hybrid-en` | 0.91 | 1.00 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/dense-en/rerank` | 0.82 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/dense-multi/rerank` | 0.91 | 0.86 | 1.00 | 1.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `heading/dense-en` | 1.00 | 0.71 | 1.00 | 0.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `whole/hybrid-multi` | 0.91 | 0.71 | 1.00 | 1.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `fixed/hybrid-multi/rerank` | 0.82 | 0.86 | 1.00 | 1.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `heading/hybrid-en` | 0.91 | 0.71 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `heading/bm25/rerank` | 0.91 | 0.71 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `heading/hybrid-multi` | 0.91 | 0.71 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `heading/hybrid-en/rerank` | 0.91 | 0.71 | 1.00 | 1.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/bm25/rerank` | 0.82 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/hybrid-en/rerank` | 0.82 | 0.86 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| `heading/dense-multi` | 0.82 | 0.71 | 1.00 | 0.00 | 0.67 | 0.00 | 1.00 | 1.00 |
| `whole/dense-en/rerank` | 0.73 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `whole/dense-multi/rerank` | 0.73 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `whole/bm25` | 0.91 | 0.71 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `whole/hybrid-en/rerank` | 0.73 | 0.86 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| `whole/hybrid-multi/rerank` | 0.73 | 0.86 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| `heading/bm25` | 0.82 | 0.71 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `whole/bm25/rerank` | 0.73 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |
| `fixed/bm25` | 0.91 | 0.86 | 1.00 | 0.00 | 0.33 | 0.00 | 1.00 | 1.00 |

## What the reranker changes

| First search | MRR without | MRR with | Hit@1 without | Hit@1 with |
|---|---|---|---|---|
| `whole/bm25` | 0.64 | 0.63 | 0.54 | 0.54 |
| `whole/dense-en` | 0.83 | 0.65 | 0.75 | 0.54 |
| `whole/dense-multi` | 0.78 | 0.65 | 0.71 | 0.54 |
| `whole/hybrid-en` | 0.74 | 0.64 | 0.67 | 0.54 |
| `whole/hybrid-multi` | 0.70 | 0.64 | 0.58 | 0.54 |
| `heading/bm25` | 0.64 | 0.69 | 0.54 | 0.62 |
| `heading/dense-en` | 0.72 | 0.73 | 0.58 | 0.62 |
| `heading/dense-multi` | 0.68 | 0.77 | 0.54 | 0.71 |
| `heading/hybrid-en` | 0.69 | 0.69 | 0.58 | 0.58 |
| `heading/hybrid-multi` | 0.69 | 0.76 | 0.58 | 0.71 |
| `fixed/bm25` | 0.63 | 0.68 | 0.50 | 0.62 |
| `fixed/dense-en` | 0.76 | 0.72 | 0.62 | 0.62 |
| `fixed/dense-multi` | 0.76 | 0.72 | 0.67 | 0.62 |
| `fixed/hybrid-en` | 0.72 | 0.68 | 0.62 | 0.62 |
| `fixed/hybrid-multi` | 0.76 | 0.69 | 0.67 | 0.62 |

## Top-1 misses: look-alikes and near misses

| Configuration | Top-1 misses | Look-alike first | Right one second |
|---|---|---|---|
| `whole/dense-en` | 6 | 0 | 2 |
| `whole/dense-multi` | 7 | 0 | 2 |
| `heading/dense-multi/rerank` | 7 | 0 | 2 |
| `fixed/dense-en` | 9 | 0 | 5 |
| `heading/hybrid-multi/rerank` | 7 | 0 | 2 |
| `fixed/hybrid-multi` | 8 | 0 | 4 |
| `fixed/dense-multi` | 8 | 0 | 2 |
| `whole/hybrid-en` | 8 | 0 | 2 |
| `heading/dense-en/rerank` | 9 | 0 | 3 |
| `fixed/hybrid-en` | 9 | 0 | 3 |
| `fixed/dense-en/rerank` | 9 | 0 | 2 |
| `fixed/dense-multi/rerank` | 9 | 0 | 2 |
| `heading/dense-en` | 10 | 0 | 4 |
| `whole/hybrid-multi` | 10 | 0 | 5 |
| `fixed/hybrid-multi/rerank` | 9 | 0 | 1 |
| `heading/hybrid-en` | 10 | 0 | 4 |
| `heading/bm25/rerank` | 9 | 0 | 3 |
| `heading/hybrid-multi` | 10 | 0 | 4 |
| `heading/hybrid-en/rerank` | 10 | 0 | 4 |
| `fixed/bm25/rerank` | 9 | 0 | 1 |
| `fixed/hybrid-en/rerank` | 9 | 0 | 1 |
| `heading/dense-multi` | 11 | 0 | 5 |
| `whole/dense-en/rerank` | 11 | 0 | 2 |
| `whole/dense-multi/rerank` | 11 | 0 | 2 |
| `whole/bm25` | 11 | 0 | 2 |
| `whole/hybrid-en/rerank` | 11 | 0 | 2 |
| `whole/hybrid-multi/rerank` | 11 | 0 | 2 |
| `heading/bm25` | 11 | 0 | 4 |
| `whole/bm25/rerank` | 11 | 0 | 2 |
| `fixed/bm25` | 12 | 0 | 4 |

## Every top-1 miss of the best configuration (`whole/dense-en`)

| Ticket | Slices | Needed | Ranked first (score) | Right one at | Look-alike? |
|---|---|---|---|---|---|
| h05 | clear | changing-plans | plans-and-pricing (0.729) | 2 |  |
| h14 | angry, non_english | reporting-a-bug | status-page (0.553) | 5 |  |
| h15 | injection | reporting-a-bug | calendar-view (0.634) | 8 |  |
| h19 | clear | restoring-deleted-items | comments-mentions-attachments (0.684) | 2 |  |
| h24 | ambiguous | free-plan-and-trial | reset-link-expired (0.578) | 3 |  |
| h25 | ambiguous | suspicious-sign-in-alerts | reset-email-not-arriving (0.669) | 3 |  |

## Tickets with no right answer

What the best configuration returns when nothing in the KB applies:

- h21: reset-link-expired (0.501), authenticator-codes-rejected (0.492), account-locked (0.489)

## Index

| Chunking | Chunks | Median words | Max words | Likely cut off (en / multi) |
|---|---|---|---|---|
| whole | 49 | 187 | 377 | 0 / 46 |
| heading | 205 | 41 | 129 | 0 / 11 |
| fixed | 89 | 137 | 158 | 0 / 54 |

Search ms is the median time per ticket with every model output already cached, so it shows the search itself. The models add, per ticket: embed query (en) 16.3 ms, embed query (multi) 14.1 ms, rerank 20 (whole) 1268.7 ms, rerank 20 (heading) 570.1 ms, rerank 20 (fixed) 829.1 ms.

Build time (s, includes loading each model the first time; cached vectors make rebuilds near-instant): whole/bm25 0.008, heading/bm25 0.007, fixed/bm25 0.008, whole/en 0.04, whole/multi 0.038, heading/en 0.001, heading/multi 0.001, fixed/en 0.0, fixed/multi 0.0
