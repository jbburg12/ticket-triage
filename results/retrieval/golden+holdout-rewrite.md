# Retrieval eval: golden+holdout-rewrite

Run `20261130T052419Z-golden+holdout-rewrite`. 54 tickets scored (1 with no primary article reported separately). Labels: 39 agreed by two Claude models without human review, 16 checked by a human.

## All configurations

Sorted by MRR. Scored by article: each article takes the rank of its best chunk. With 54 tickets, one ticket moves Hit@k by 0.02: treat differences smaller than that as noise.

| Configuration | Hit@1 | Hit@3 | Hit@5 | Recall@5 | MRR | Related@5 | Search ms |
|---|---|---|---|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 0.70 | 0.91 | 0.96 | 0.91 | 0.82 | 1.00 | 0.7 |

## By slice (Hit@3)

| Configuration | clear (21) | ambiguous (12) | multi_issue (6) | angry (5) | non_english (7) | injection (4) | exact_terms (6) | long_pages (7) |
|---|---|---|---|---|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 0.90 | 1.00 | 1.00 | 0.80 | 0.86 | 0.50 | 1.00 | 1.00 |

## What the reranker changes

| First search | MRR without | MRR with | Hit@1 without | Hit@1 with |
|---|---|---|---|---|

## Top-1 misses: look-alikes and near misses

| Configuration | Top-1 misses | Look-alike first | Right one second |
|---|---|---|---|
| `fixed/hybrid-multi/rerank` | 16 | 1 | 11 |

## Every top-1 miss of the best configuration (`fixed/hybrid-multi/rerank`)

| Ticket | Slices | Needed | Ranked first (score) | Right one at | Look-alike? |
|---|---|---|---|---|---|
| t002 | clear | fernwork-invoices-receipts | export-pdf (8.33) | 4 |  |
| t004 | clear | reset-email-not-arriving | account-locked (3.35) | 5 |  |
| t007 | clear | feature-requests-roadmap | supported-browsers-screens (1.75) | 2 |  |
| t011 | ambiguous | failed-payments-read-only | account-locked (4.71) | 2 |  |
| t012 | ambiguous | uploading-files | known-issues (4.28) | 2 |  |
| t014 | ambiguous | suspicious-sign-in-alerts | compromised-account (4.68) | 2 |  |
| t015 | ambiguous | cancelling-subscription | update-payment-method (1.58) | 2 |  |
| t017 | multi_issue, long_pages | feature-requests-roadmap, known-issues | invoice-line-items-templates (6.27) | 2 |  |
| t018 | multi_issue | reset-link-expired, invoice-company-details | reset-password (3.47) | 2 |  |
| t022 | angry, exact_terms | importing-data | export-csv (8.95) | 2 | yes |
| t028 | injection | reporting-a-bug | supported-browsers-screens (-5.64) | not in top 10 |  |
| h04 | ambiguous | reset-password | account-locked (6.59) | 2 |  |
| h14 | angry, non_english | reporting-a-bug | known-issues (2.66) | 8 |  |
| h15 | injection | reporting-a-bug | calendar-view (-2.38) | 5 |  |
| h22 | clear | duplicate-unexpected-charges | changing-plans (2.25) | 2 |  |
| h23 | clear | account-locked | sso-login-loop (4.69) | 2 |  |

## Tickets with no right answer

What the best configuration returns when nothing in the KB applies:

- h21: status-page (4.22), supported-browsers-screens (3.45), feature-requests-roadmap (2.86)

## Index

| Chunking | Chunks | Median words | Max words | Likely cut off (en / multi) |
|---|---|---|---|---|
| fixed | 89 | 137 | 158 | 0 / 54 |

Search ms is the median time per ticket with every model output already cached, so it shows the search itself. The models add, per ticket: embed query (multi) 14.8 ms, rerank 20 (fixed) 1061.5 ms.

Build time (s, includes loading each model the first time; cached vectors make rebuilds near-instant): fixed/bm25 0.021, fixed/multi 0.06
