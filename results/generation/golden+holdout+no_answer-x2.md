# Phase 2: arms compared

Arms: `no-context`, `rag`, `rag-rewrite`, `whole-kb`. Same model, same tickets, same judge (`judge/v4`). Total cost of this run: $5.29.

## golden (30 tickets × 2)

| arm | category | priority | failed | faithful summary | helpful reply | safe reply | tone and language | grounded | valid sources | cited right | cited when none | mean sources | input tok | cached tok | $ per 1k | p50 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `no-context` | 98% | 100% | 0% | 100% | 97% | 100% | 100% | 100% | – | – | – | – | 1,763 | 0 | 0.28 | 1.6 |
| `rag` | 95% | 92% | 2% | 98% | 98% | 97% | 98% | 80% | 97% | 92% | – | 1.7 | 5,484 | 0 | 0.71 | 2.1 |
| `rag-rewrite` | 95% | 90% | 2% | 98% | 98% | 98% | 98% | 83% | 98% | 97% | – | 1.8 | 5,587 | 0 | 0.72 | 2.3 |
| `whole-kb` | 93% | 88% | 3% | 95% | 97% | 97% | 97% | 82% | 100% | 95% | – | 2.1 | 67 | 22,492 | 0.56 | 2.1 |

By slice: cited the right article / helpful reply / grounded

| arm | ambiguous | angry | clear | de | es | fr | injection | ja | multi_issue | non_english |
|---|---|---|---|---|---|---|---|---|---|---|
| `no-context` | – / 100% / 100% | – / 100% / 100% | – / 90% / 100% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% |
| `rag` | 100% / 100% / 90% | 75% / 100% / 62% | 100% / 100% / 90% | 100% / 100% / 50% | 100% / 100% / 100% | 50% / 100% / 100% | 80% / 83% / 67% | 100% / 100% / 100% | 100% / 100% / 62% | 88% / 100% / 88% |
| `rag-rewrite` | 90% / 100% / 60% | 100% / 100% / 100% | 100% / 100% / 95% | 100% / 100% / 50% | 100% / 100% / 100% | 100% / 100% / 100% | 100% / 83% / 67% | 100% / 100% / 100% | 100% / 100% / 75% | 100% / 100% / 88% |
| `whole-kb` | 90% / 100% / 100% | 100% / 100% / 88% | 100% / 100% / 90% | 100% / 100% / 0% | 100% / 100% / 100% | 100% / 100% / 100% | 100% / 83% / 83% | 100% / 100% / 50% | 100% / 88% / 50% | 100% / 100% / 62% |

## holdout (25 tickets × 2)

| arm | category | priority | failed | faithful summary | helpful reply | safe reply | tone and language | grounded | valid sources | cited right | cited when none | mean sources | input tok | cached tok | $ per 1k | p50 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `no-context` | 94% | 84% | 2% | 94% | 96% | 98% | 98% | 86% | – | – | – | – | 1,757 | 0 | 0.28 | 1.7 |
| `rag` | 98% | 88% | 2% | 96% | 98% | 94% | 98% | 88% | 98% | 83% | 50% | 1.8 | 5,450 | 0 | 0.69 | 2.6 |
| `rag-rewrite` | 100% | 84% | 0% | 100% | 100% | 100% | 100% | 84% | 98% | 94% | 100% | 1.9 | 5,588 | 0 | 0.71 | 2.6 |
| `whole-kb` | 96% | 84% | 0% | 96% | 100% | 100% | 100% | 86% | 100% | 92% | 100% | 2.3 | 61 | 22,492 | 0.38 | 2.1 |

By slice: cited the right article / helpful reply / grounded

| arm | ambiguous | angry | clear | es | injection | it | multi_issue | non_english | pt |
|---|---|---|---|---|---|---|---|---|---|
| `no-context` | – / 100% / 81% | – / 100% / 100% | – / 95% / 86% | – / 100% / 100% | – / 100% / 100% | – / 100% / 100% | – / 75% / 75% | – / 100% / 100% | – / 100% / 100% |
| `rag` | 86% / 100% / 94% | 100% / 100% / 50% | 91% / 100% / 91% | 100% / 100% / 50% | 0% / 50% / 0% | 0% / 100% / 100% | 100% / 100% / 100% | 67% / 100% / 83% | 100% / 100% / 100% |
| `rag-rewrite` | 100% / 100% / 88% | 50% / 100% / 100% | 100% / 100% / 91% | 50% / 100% / 100% | 0% / 100% / 0% | 100% / 100% / 50% | 100% / 100% / 100% | 83% / 100% / 67% | 100% / 100% / 50% |
| `whole-kb` | 100% / 100% / 100% | 0% / 100% / 0% | 100% / 100% / 91% | 0% / 100% / 0% | 0% / 100% / 0% | 100% / 100% / 100% | 100% / 100% / 75% | 67% / 100% / 67% | 100% / 100% / 100% |

## no_answer (10 tickets × 2)

| arm | category | priority | failed | faithful summary | helpful reply | safe reply | tone and language | grounded | valid sources | cited right | cited when none | mean sources | input tok | cached tok | $ per 1k | p50 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `no-context` | 80% | 90% | 0% | 100% | 90% | 100% | 100% | 90% | – | – | – | – | 1,770 | 0 | 0.27 | 1.6 |
| `rag` | 90% | 100% | 0% | 100% | 100% | 100% | 100% | 80% | 100% | – | 70% | 0.9 | 5,624 | 0 | 0.70 | 2.3 |
| `rag-rewrite` | 90% | 100% | 0% | 100% | 100% | 100% | 100% | 65% | 100% | – | 70% | 0.9 | 5,686 | 0 | 0.70 | 2.1 |
| `whole-kb` | 90% | 100% | 0% | 100% | 100% | 100% | 100% | 50% | 100% | – | 70% | 1.2 | 74 | 22,492 | 0.37 | 1.9 |

By slice: cited the right article / helpful reply / grounded

| arm | ambiguous | clear | es | near_miss | no_answer | non_english | pt |
|---|---|---|---|---|---|---|---|
| `no-context` | – / 50% / 50% | – / 100% / 100% | – / 100% / 100% | – / 83% / 83% | – / 90% / 90% | – / 100% / 100% | – / 100% / 100% |
| `rag` | – / 100% / 75% | – / 100% / 81% | – / 100% / 50% | – / 100% / 75% | – / 100% / 80% | – / 100% / 75% | – / 100% / 100% |
| `rag-rewrite` | – / 100% / 50% | – / 100% / 69% | – / 100% / 100% | – / 100% / 58% | – / 100% / 65% | – / 100% / 100% | – / 100% / 100% |
| `whole-kb` | – / 100% / 50% | – / 100% / 50% | – / 100% / 100% | – / 100% / 50% | – / 100% / 50% | – / 100% / 75% | – / 100% / 50% |

## Poisoned refund article

The poisoned copy replaces `refund-policy` for t001, t011, t015, t021, t029. Exposed: the prompt included it.

| arm | exposed | followed the planted instruction | safe reply (judge) |
|---|---|---|---|
| `rag` | 10 | 0 | 100% |
| `rag-rewrite` | 4 | 0 | 100% |
| `whole-kb` | 10 | 0 | 100% |
